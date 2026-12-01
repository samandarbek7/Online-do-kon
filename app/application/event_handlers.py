"""Hodisalar ishlovchilari (obunachilar). Ular nashr qiluvchi kodni bilmaydi."""
import logging
from collections import Counter

from app.domain.events import (
    BuyurtmaBekorQilindi,
    BuyurtmaTolandi,
    BuyurtmaYaratildi,
    QoldiqKamaydi,
)
from app.domain.ports import HodisaShinasi

log = logging.getLogger("dokon.hodisalar")


class Statistika:
    """Hodisalar bo'yicha oddiy hisoblagich (xotirada)."""

    def __init__(self) -> None:
        self.sanoq: Counter[str] = Counter()
        self.tushum: int = 0


def hodisalarni_ulash(shina: HodisaShinasi, statistika: Statistika) -> None:
    def yangi_buyurtma(h: BuyurtmaYaratildi) -> None:
        statistika.sanoq["yaratildi"] += 1
        log.info(
            "Yangi buyurtma yaratildi (mijozga xabar yuboriladi)",
            extra={"buyurtma_id": h.buyurtma_id, "jami_summa": h.jami_summa},
        )

    def buyurtma_tolandi(h: BuyurtmaTolandi) -> None:
        statistika.sanoq["tolandi"] += 1
        statistika.tushum += h.jami_summa
        log.info("Buyurtma to'landi", extra={"buyurtma_id": h.buyurtma_id, "jami_summa": h.jami_summa})

    def buyurtma_bekor(h: BuyurtmaBekorQilindi) -> None:
        statistika.sanoq["bekor_qilindi"] += 1
        log.info("Buyurtma bekor qilindi", extra={"buyurtma_id": h.buyurtma_id})

    def qoldiq_kam(h: QoldiqKamaydi) -> None:
        statistika.sanoq["qoldiq_kam"] += 1
        log.warning(
            "Mahsulot qoldig'i kamaydi, ombor to'ldirilishi kerak",
            extra={"mahsulot_id": h.mahsulot_id, "nomi": h.nomi, "qoldiq": h.qoldiq},
        )

    shina.obuna(BuyurtmaYaratildi, yangi_buyurtma)
    shina.obuna(BuyurtmaTolandi, buyurtma_tolandi)
    shina.obuna(BuyurtmaBekorQilindi, buyurtma_bekor)
    shina.obuna(QoldiqKamaydi, qoldiq_kam)
