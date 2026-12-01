def test_royxat_hamma_uchun_ochiq(client, mahsulot_yaratish):
    mahsulot_yaratish("Noutbuk")
    javob = client.get("/mahsulotlar")
    assert javob.status_code == 200
    assert [m["nomi"] for m in javob.json()] == ["Noutbuk"]


def test_topilmadi_404(client):
    javob = client.get("/mahsulotlar/999")
    assert javob.status_code == 404
    assert javob.json() == {"detail": "Mahsulot topilmadi"}


def test_id_bo_yicha_olish(client, mahsulot_yaratish):
    m = mahsulot_yaratish("Sichqoncha", 150000, 3)
    javob = client.get(f"/mahsulotlar/{m['id']}")
    assert javob.status_code == 200
    assert javob.json() == {"id": m["id"], "nomi": "Sichqoncha", "narx": 150000, "qoldiq": 3}


def test_tokensiz_yaratib_bolmaydi(client):
    assert client.post("/mahsulotlar", json={"nomi": "A", "narx": 1}).status_code == 401


def test_mijoz_mahsulot_yarata_olmaydi(client, mijoz_yaratish):
    javob = client.post("/mahsulotlar", json={"nomi": "A", "narx": 1}, headers=mijoz_yaratish())
    assert javob.status_code == 403


def test_admin_yaratadi_201_va_location(client, admin_sarlavha):
    javob = client.post(
        "/mahsulotlar", json={"nomi": "Klaviatura", "narx": 350000, "qoldiq": 5}, headers=admin_sarlavha
    )
    assert javob.status_code == 201
    assert javob.headers["location"] == f"/mahsulotlar/{javob.json()['id']}"


def test_notogri_malumot_422(client, admin_sarlavha):
    for tana in ({"nomi": "A", "narx": 0}, {"nomi": "", "narx": 10}, {"nomi": "A", "narx": 10, "qoldiq": -1}):
        assert client.post("/mahsulotlar", json=tana, headers=admin_sarlavha).status_code == 422


def test_qisman_yangilash(client, admin_sarlavha, mahsulot_yaratish):
    m = mahsulot_yaratish("Noutbuk", 1000, 10)
    javob = client.patch(f"/mahsulotlar/{m['id']}", json={"narx": 1500}, headers=admin_sarlavha)
    assert javob.status_code == 200
    assert javob.json()["narx"] == 1500
    assert javob.json()["nomi"] == "Noutbuk"


def test_mavjud_bolmagan_mahsulotni_yangilash_404(client, admin_sarlavha):
    assert client.patch("/mahsulotlar/999", json={"narx": 5}, headers=admin_sarlavha).status_code == 404


def test_ochirish_204(client, admin_sarlavha, mahsulot_yaratish):
    m = mahsulot_yaratish()
    assert client.delete(f"/mahsulotlar/{m['id']}", headers=admin_sarlavha).status_code == 204
    assert client.get(f"/mahsulotlar/{m['id']}").status_code == 404


def test_buyurtmada_ishlatilgan_mahsulotni_ochirib_bolmaydi(
    client, admin_sarlavha, mahsulot_yaratish, mijoz_yaratish
):
    m = mahsulot_yaratish()
    client.post(
        "/buyurtmalar", json={"qatorlar": [{"mahsulot_id": m["id"], "miqdor": 1}]}, headers=mijoz_yaratish()
    )
    assert client.delete(f"/mahsulotlar/{m['id']}", headers=admin_sarlavha).status_code == 409


def test_sahifalash(client, mahsulot_yaratish):
    for i in range(5):
        mahsulot_yaratish(f"M{i}")
    javob = client.get("/mahsulotlar", params={"skip": 1, "limit": 2})
    assert [m["nomi"] for m in javob.json()] == ["M1", "M2"]


def test_notogri_sahifalash_parametri_422(client):
    assert client.get("/mahsulotlar", params={"limit": 0}).status_code == 422
    assert client.get("/mahsulotlar", params={"limit": 1000}).status_code == 422
    assert client.get("/mahsulotlar", params={"skip": -1}).status_code == 422
