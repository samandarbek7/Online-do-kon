"""Tizimni namoyish qilish: server ishga tushirmasdan, butun senariyni bosqichma-bosqich bajaradi.

Ishga tushirish (loyiha papkasidan):  python -m scripts.demo
"""
import json
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


def qadam(raqam: int, matn: str) -> None:
    print(f"\n[{raqam}] {matn}")


def korsat(javob) -> None:
    try:
        tana = json.dumps(javob.json(), ensure_ascii=False)
    except ValueError:
        tana = javob.text
    print(f"    -> {javob.status_code} {tana[:150]}")


def token(c: TestClient, login: str, parol: str) -> dict:
    t = c.post("/auth/kirish", json={"login": login, "parol": parol}).json()["access_token"]
    return {"Authorization": f"Bearer {t}"}


def main() -> None:
    with tempfile.TemporaryDirectory() as papka:
        sozlamalar = Settings(
            database_url=f"sqlite:///{Path(papka) / 'demo.db'}",
            parol_iteratsiya=1000,
            log_daraja="ERROR",
        )
        app = create_app(sozlamalar)
        with TestClient(app) as c:
            statistika = app.state.container.statistika
            print("=== Online do'kon: namoyish ===")

            qadam(1, "Tizim holati (migratsiyalar bajarilgan, baza tayyor)")
            korsat(c.get("/health"))

            qadam(2, "Mahsulotlar katalogi (hamma uchun ochiq)")
            korsat(c.get("/mahsulotlar"))

            qadam(3, "Tokensiz buyurtma berishga urinish -> 401")
            korsat(c.post("/buyurtmalar", json={"qatorlar": [{"mahsulot_id": 1, "miqdor": 1}]}))

            qadam(4, "Mijoz ro'yxatdan o'tadi va tizimga kiradi")
            korsat(c.post("/auth/royxatdan-otish", json={"login": "ali", "parol": "maxfiy123"}))
            ali = token(c, "ali", "maxfiy123")

            qadam(5, "Mijoz mahsulot qo'shishga urinadi -> 403 (faqat admin)")
            korsat(c.post("/mahsulotlar", json={"nomi": "X", "narx": 1}, headers=ali))

            qadam(6, "Administrator yangi mahsulot qo'shadi")
            admin = token(c, "admin", "admin123")
            korsat(c.post("/mahsulotlar", json={"nomi": "Quloqchin", "narx": 200000, "qoldiq": 6}, headers=admin))

            qadam(7, "Mijoz buyurtma beradi: 2 ta noutbuk + 3 ta quloqchin")
            javob = c.post(
                "/buyurtmalar",
                json={"qatorlar": [{"mahsulot_id": 1, "miqdor": 2}, {"mahsulot_id": 4, "miqdor": 3}]},
                headers=ali,
            )
            korsat(javob)
            buyurtma_id = javob.json()["id"]

            qadam(8, "Ombor qoldig'i kamaydi (noutbuk 10 -> 8)")
            korsat(c.get("/mahsulotlar/1"))

            qadam(9, "Qoldiqdan ko'p buyurtma -> 409, tranzaksiya bekor qilinadi")
            korsat(c.post("/buyurtmalar", json={"qatorlar": [{"mahsulot_id": 2, "miqdor": 5}, {"mahsulot_id": 1, "miqdor": 99}]}, headers=ali))
            print("    sichqoncha qoldig'i o'zgarmagan:", c.get("/mahsulotlar/2").json()["qoldiq"])

            qadam(10, "Buyurtmani to'lash")
            korsat(c.post(f"/buyurtmalar/{buyurtma_id}/tolash", headers=ali))

            qadam(11, "To'langan buyurtmani bekor qilib bo'lmaydi -> 409")
            korsat(c.post(f"/buyurtmalar/{buyurtma_id}/bekor-qilish", headers=ali))

            qadam(12, "Boshqa mijoz bu buyurtmani ko'ra olmaydi -> 403")
            c.post("/auth/royxatdan-otish", json={"login": "vali", "parol": "maxfiy123"})
            korsat(c.get(f"/buyurtmalar/{buyurtma_id}", headers=token(c, "vali", "maxfiy123")))

            qadam(13, "Hodisalar orqali yig'ilgan statistika")
            print(f"    hodisalar: {dict(statistika.sanoq)}, tushum: {statistika.tushum:,} so'm")

            qadam(14, "Prometheus ko'rsatkichlaridan namuna")
            for qator in c.get("/metrics").text.splitlines():
                if qator.startswith("dokon_buyurtmalar_jami_total"):
                    print("    " + qator)

            print("\n=== Namoyish yakunlandi ===")


if __name__ == "__main__":
    main()
