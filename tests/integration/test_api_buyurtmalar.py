def _buyurtma(client, sarlavha, *qatorlar):
    tana = {"qatorlar": [{"mahsulot_id": m, "miqdor": k} for m, k in qatorlar]}
    return client.post("/buyurtmalar", json=tana, headers=sarlavha)


def test_tokensiz_buyurtma_berib_bolmaydi(client):
    assert client.post("/buyurtmalar", json={"qatorlar": []}).status_code == 401


def test_buyurtma_yaratish(client, mahsulot_yaratish, mijoz_yaratish):
    a = mahsulot_yaratish("A", 1000, 10)
    b = mahsulot_yaratish("B", 500, 10)
    javob = _buyurtma(client, mijoz_yaratish(), (a["id"], 2), (b["id"], 1))
    assert javob.status_code == 201
    tana = javob.json()
    assert tana["jami_summa"] == 2500
    assert tana["holati"] == "yangi"
    assert len(tana["qatorlar"]) == 2
    assert javob.headers["location"] == f"/buyurtmalar/{tana['id']}"
    assert client.get(f"/mahsulotlar/{a['id']}").json()["qoldiq"] == 8


def test_qoldiq_yetmasa_409_va_hech_narsa_ozgarmaydi(client, mahsulot_yaratish, mijoz_yaratish):
    a = mahsulot_yaratish("A", 1000, 10)
    b = mahsulot_yaratish("B", 500, 1)
    mijoz = mijoz_yaratish()
    javob = _buyurtma(client, mijoz, (a["id"], 3), (b["id"], 5))
    assert javob.status_code == 409
    # tranzaksiya bekor qilingan: A ning qoldig'i ham o'zgarmagan
    assert client.get(f"/mahsulotlar/{a['id']}").json()["qoldiq"] == 10
    assert client.get("/buyurtmalar", headers=mijoz).json() == []


def test_mavjud_bolmagan_mahsulot_404(client, mijoz_yaratish):
    assert _buyurtma(client, mijoz_yaratish(), (999, 1)).status_code == 404


def test_bosh_yoki_notogri_buyurtma_422(client, mijoz_yaratish):
    mijoz = mijoz_yaratish()
    assert client.post("/buyurtmalar", json={"qatorlar": []}, headers=mijoz).status_code == 422
    assert _buyurtma(client, mijoz, (1, 0)).status_code == 422


def test_mijoz_faqat_oz_buyurtmalarini_koradi(client, mahsulot_yaratish, mijoz_yaratish):
    m = mahsulot_yaratish()
    bir = mijoz_yaratish("mijoz1")
    ikki = mijoz_yaratish("mijoz2")
    _buyurtma(client, bir, (m["id"], 1))
    _buyurtma(client, ikki, (m["id"], 1))
    assert len(client.get("/buyurtmalar", headers=bir).json()) == 1
    assert len(client.get("/buyurtmalar", headers=ikki).json()) == 1


def test_admin_hamma_buyurtmalarni_koradi(client, admin_sarlavha, mahsulot_yaratish, mijoz_yaratish):
    m = mahsulot_yaratish()
    _buyurtma(client, mijoz_yaratish("mijoz1"), (m["id"], 1))
    _buyurtma(client, mijoz_yaratish("mijoz2"), (m["id"], 1))
    assert len(client.get("/buyurtmalar", headers=admin_sarlavha).json()) == 2


def test_boshqa_mijoz_buyurtmasiga_403(client, mahsulot_yaratish, mijoz_yaratish):
    m = mahsulot_yaratish()
    bir = mijoz_yaratish("mijoz1")
    ikki = mijoz_yaratish("mijoz2")
    bid = _buyurtma(client, bir, (m["id"], 1)).json()["id"]
    assert client.get(f"/buyurtmalar/{bid}", headers=ikki).status_code == 403
    assert client.post(f"/buyurtmalar/{bid}/tolash", headers=ikki).status_code == 403
    assert client.get(f"/buyurtmalar/{bid}", headers=bir).status_code == 200


def test_mavjud_bolmagan_buyurtma_404(client, mijoz_yaratish):
    assert client.get("/buyurtmalar/999", headers=mijoz_yaratish()).status_code == 404


def test_tolash_va_qayta_tolash(client, mahsulot_yaratish, mijoz_yaratish):
    m = mahsulot_yaratish()
    mijoz = mijoz_yaratish()
    bid = _buyurtma(client, mijoz, (m["id"], 1)).json()["id"]
    javob = client.post(f"/buyurtmalar/{bid}/tolash", headers=mijoz)
    assert javob.status_code == 200
    assert javob.json()["holati"] == "tolangan"
    assert client.post(f"/buyurtmalar/{bid}/tolash", headers=mijoz).status_code == 409


def test_bekor_qilish_qoldiqni_qaytaradi(client, mahsulot_yaratish, mijoz_yaratish):
    m = mahsulot_yaratish("A", 1000, 10)
    mijoz = mijoz_yaratish()
    bid = _buyurtma(client, mijoz, (m["id"], 4)).json()["id"]
    assert client.get(f"/mahsulotlar/{m['id']}").json()["qoldiq"] == 6
    javob = client.post(f"/buyurtmalar/{bid}/bekor-qilish", headers=mijoz)
    assert javob.json()["holati"] == "bekor_qilingan"
    assert client.get(f"/mahsulotlar/{m['id']}").json()["qoldiq"] == 10


def test_tolangan_buyurtmani_bekor_qilib_bolmaydi(client, mahsulot_yaratish, mijoz_yaratish):
    m = mahsulot_yaratish()
    mijoz = mijoz_yaratish()
    bid = _buyurtma(client, mijoz, (m["id"], 1)).json()["id"]
    client.post(f"/buyurtmalar/{bid}/tolash", headers=mijoz)
    assert client.post(f"/buyurtmalar/{bid}/bekor-qilish", headers=mijoz).status_code == 409
