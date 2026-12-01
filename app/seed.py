"""Boshlang'ich ma'lumotlar: administrator va namunaviy mahsulotlar."""
import logging

from app.container import Container

log = logging.getLogger("dokon.seed")

NAMUNA_MAHSULOTLAR = [
    ("Noutbuk", 7_500_000, 10),
    ("Sichqoncha", 150_000, 50),
    ("Klaviatura", 350_000, 25),
]


def boshlangich_malumotlar(container: Container) -> None:
    s = container.sozlamalar
    if s.admin_yaratish:
        container.auth_xizmati.admin_yaratish_agar_yoq(s.admin_login, s.admin_parol)
    if s.demo_mahsulotlar and container.mahsulot_xizmati.soni() == 0:
        for nomi, narx, qoldiq in NAMUNA_MAHSULOTLAR:
            container.mahsulot_xizmati.yaratish(nomi, narx, qoldiq)
        log.info("Namunaviy mahsulotlar qo'shildi", extra={"soni": len(NAMUNA_MAHSULOTLAR)})
