"""Ko'rsatkichlarni yig'ish (Prometheus formatida)."""
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

from app.domain.events import (
    BuyurtmaBekorQilindi,
    BuyurtmaTolandi,
    BuyurtmaYaratildi,
    QoldiqKamaydi,
)
from app.domain.ports import HodisaShinasi

HTTP_SOROVLAR = Counter(
    "dokon_http_sorovlar_jami", "HTTP so'rovlar soni", ["metod", "yol", "status"]
)
HTTP_DAVOMIYLIK = Histogram(
    "dokon_http_sorov_davomiyligi_soniya", "HTTP so'rovni bajarish vaqti", ["metod", "yol"]
)
BUYURTMALAR = Counter("dokon_buyurtmalar_jami", "Buyurtmalar soni holat bo'yicha", ["holat"])
QOLDIQ_OGOHLANTIRISH = Counter(
    "dokon_qoldiq_ogohlantirish_jami", "Qoldiq kamayganligi haqidagi ogohlantirishlar soni"
)


def hodisalarni_kuzatish(shina: HodisaShinasi) -> None:
    """Biznes hodisalarini ko'rsatkichlarga aylantiradi."""
    shina.obuna(BuyurtmaYaratildi, lambda h: BUYURTMALAR.labels("yaratildi").inc())
    shina.obuna(BuyurtmaTolandi, lambda h: BUYURTMALAR.labels("tolandi").inc())
    shina.obuna(BuyurtmaBekorQilindi, lambda h: BUYURTMALAR.labels("bekor_qilindi").inc())
    shina.obuna(QoldiqKamaydi, lambda h: QOLDIQ_OGOHLANTIRISH.inc())


def matn_korinishida() -> tuple[bytes, str]:
    return generate_latest(), CONTENT_TYPE_LATEST
