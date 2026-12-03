import json
import logging

from app.infrastructure.logging_config import JsonFormatter


def test_health(client):
    javob = client.get("/health")
    assert javob.status_code == 200
    assert javob.json()["holat"] == "ok"


def test_bosh_sahifa(client):
    javob = client.get("/")
    assert javob.status_code == 200
    assert "ishlayapti" in javob.json()["xabar"]
    # do'konning veb-sahifasi ham ochiladi
    dokon = client.get("/dokon")
    assert dokon.status_code == 200
    assert dokon.headers["content-type"].startswith("text/html")
    assert "Online do'kon" in dokon.text


def test_request_id_javobda_qaytariladi(client):
    javob = client.get("/", headers={"X-Request-ID": "abc-123"})
    assert javob.headers["x-request-id"] == "abc-123"


def test_request_id_avtomatik_beriladi(client):
    assert len(client.get("/").headers["x-request-id"]) == 12


def test_metrikalar_sorovlarni_sanaydi(client):
    client.get("/mahsulotlar")
    matn = client.get("/metrics").text
    assert "dokon_http_sorovlar_jami" in matn
    assert 'yol="/mahsulotlar"' in matn


def test_noma_lum_yol_metrikada_tanilmagan_deb_yoziladi(client):
    client.get("/bunday-yol-yoq-12345")
    matn = client.get("/metrics").text
    assert "bunday-yol-yoq-12345" not in matn  # yo'llar sonini cheksiz o'stirmaslik uchun


def test_biznes_metrikasi_buyurtmada_oshadi(client, mahsulot_yaratish, mijoz_yaratish):
    m = mahsulot_yaratish("A", 100, 10)
    client.post(
        "/buyurtmalar", json={"qatorlar": [{"mahsulot_id": m["id"], "miqdor": 1}]}, headers=mijoz_yaratish()
    )
    assert 'dokon_buyurtmalar_jami_total{holat="yaratildi"}' in client.get("/metrics").text


def test_json_log_formati():
    yozuv = logging.LogRecord("dokon.test", logging.INFO, __file__, 1, "Salom %s", ("dunyo",), None)
    yozuv.buyurtma_id = 5
    tahlil = json.loads(JsonFormatter().format(yozuv))
    assert tahlil["xabar"] == "Salom dunyo"
    assert tahlil["daraja"] == "INFO"
    assert tahlil["buyurtma_id"] == 5
    assert "request_id" in tahlil
