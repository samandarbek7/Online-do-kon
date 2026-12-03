"""Boshlang'ich ma'lumotlar: administrator va namunaviy mahsulotlar."""
import logging

from app.container import Container

log = logging.getLogger("dokon.seed")

NAMUNA_MAHSULOTLAR = [
    ("MacBook Air M3", 14_500_000, 12),
    ("ASUS ROG Strix G16", 18_200_000, 8),
    ("iPhone 16 Pro", 15_800_000, 15),
    ("Samsung Galaxy S24 Ultra", 13_900_000, 14),
    ("Sony WH-1000XM5", 4_200_000, 25),
    ("Logitech MX Master 3S", 1_350_000, 30),
    ("Lenovo Legion Pro 5", 19_500_000, 6),
    ("HP Spectre x360 14", 16_400_000, 9),
    ("Dell XPS 15 9530", 22_300_000, 5),
    ("iPhone 15", 10_400_000, 20),
    ("Xiaomi 14 Ultra", 12_800_000, 11),
    ("Google Pixel 9 Pro", 13_200_000, 10),
    ("Apple Watch Ultra 2", 9_800_000, 16),
    ("AirPods Pro 2 (USB-C)", 3_100_000, 40),
    ("Keychron K2 Pro Klaviatura", 1_650_000, 22),
    ("Samsung Odyssey G7 Monitor", 6_900_000, 7),
    ("iPad Air M2 11", 8_400_000, 18),
    ("JBL Charge 5 Kalonka", 2_150_000, 35),
]


def boshlangich_malumotlar(container: Container) -> None:
    s = container.sozlamalar
    if s.admin_yaratish:
        container.auth_xizmati.admin_yaratish_agar_yoq(s.admin_login, s.admin_parol)
    if s.demo_mahsulotlar and container.mahsulot_xizmati.soni() == 0:
        for nomi, narx, qoldiq in NAMUNA_MAHSULOTLAR:
            container.mahsulot_xizmati.yaratish(nomi, narx, qoldiq)
        log.info("Namunaviy mahsulotlar qo'shildi", extra={"soni": len(NAMUNA_MAHSULOTLAR)})