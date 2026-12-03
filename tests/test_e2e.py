"""Tizimni boshdan oxirigacha tekshiruvchi sinov (L15): barcha qatlamlar birgalikda ishlaydi."""
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


def test_toliq_senariy(tmp_path):
    sozlamalar = Settings(
        database_url=f"sqlite:///{tmp_path / 'e2e.db'}",
        secret_key="e2e-secret-key-e2e-secret-key-e2e-12345",
        parol_iteratsiya=1000,
        log_daraja="WARNING",
    )
    app = create_app(sozlamalar)
    with TestClient(app) as c:
        statistika = app.state.container.statistika

        # 1. Migratsiya va boshlang'ich ma'lumotlar: 3 ta namunaviy mahsulot yaratilgan
        assert c.get("/health").json()["holat"] == "ok"
        katalog = c.get("/mahsulotlar").json()
        assert len(katalog) == 18
        assert katalog[0]["nomi"] == "MacBook Air M3"

        # 2. Administrator yangi mahsulot qo'shadi
        admin = {
            "Authorization": "Bearer "
            + c.post("/auth/kirish", json={"login": "admin", "parol": "admin123"}).json()["access_token"]
        }
        yangi = c.post(
            "/mahsulotlar", json={"nomi": "Quloqchin", "narx": 200000, "qoldiq": 6}, headers=admin
        ).json()

        # 3. Mijoz ro'yxatdan o'tadi va buyurtma beradi
        c.post("/auth/royxatdan-otish", json={"login": "ali", "parol": "maxfiy123"})
        ali = {
            "Authorization": "Bearer "
            + c.post("/auth/kirish", json={"login": "ali", "parol": "maxfiy123"}).json()["access_token"]
        }
        buyurtma = c.post(
            "/buyurtmalar",
            json={"qatorlar": [{"mahsulot_id": 1, "miqdor": 2}, {"mahsulot_id": yangi["id"], "miqdor": 3}]},
            headers=ali,
        ).json()
        assert buyurtma["jami_summa"] == 2 * 14_500_000 + 3 * 200_000

        # 4. Ombor qoldig'i kamaydi; Quloqchin qoldig'i 3 ga tushdi (ogohlantirish hodisasi)
        assert c.get("/mahsulotlar/1").json()["qoldiq"] == 10
        assert c.get(f"/mahsulotlar/{yangi['id']}").json()["qoldiq"] == 3
        assert statistika.sanoq["qoldiq_kam"] == 1

        # 5. To'lov; tushum hodisalar orqali hisoblanadi
        assert c.post(f"/buyurtmalar/{buyurtma['id']}/tolash", headers=ali).json()["holati"] == "tolangan"
        assert statistika.tushum == buyurtma["jami_summa"]

        # 6. Ikkinchi buyurtma bekor qilinadi va qoldiq qaytadi
        ikkinchi = c.post(
            "/buyurtmalar", json={"qatorlar": [{"mahsulot_id": 2, "miqdor": 5}]}, headers=ali
        ).json()
        assert c.get("/mahsulotlar/2").json()["qoldiq"] == 3
        c.post(f"/buyurtmalar/{ikkinchi['id']}/bekor-qilish", headers=ali)
        assert c.get("/mahsulotlar/2").json()["qoldiq"] == 8

        # 7. Xavfsizlik: boshqa mijoz buyurtmani ko'ra olmaydi, admin ko'ra oladi
        c.post("/auth/royxatdan-otish", json={"login": "vali", "parol": "maxfiy123"})
        vali = {
            "Authorization": "Bearer "
            + c.post("/auth/kirish", json={"login": "vali", "parol": "maxfiy123"}).json()["access_token"]
        }
        assert c.get(f"/buyurtmalar/{buyurtma['id']}", headers=vali).status_code == 403
        assert len(c.get("/buyurtmalar", headers=admin).json()) == 2

        # 8. Kuzatuv: ko'rsatkichlar yig'ilgan
        metrikalar = c.get("/metrics").text
        assert 'dokon_buyurtmalar_jami_total{holat="yaratildi"}' in metrikalar
        assert 'dokon_buyurtmalar_jami_total{holat="tolandi"}' in metrikalar
