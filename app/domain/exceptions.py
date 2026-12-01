"""Domen (predmet sohasi) xatolari. HTTP haqida hech narsa bilmaydi."""


class DomainXato(Exception):
    """Barcha biznes xatolarining asosiy sinfi."""

    def __init__(self, xabar: str):
        super().__init__(xabar)
        self.xabar = xabar


class TopilmadiXato(DomainXato):
    """So'ralgan obyekt mavjud emas."""


class NotogriMalumotXato(DomainXato):
    """Kiritilgan ma'lumot biznes qoidalariga zid."""


class QoldiqYetarliEmasXato(DomainXato):
    """Omborda mahsulot yetarli emas."""


class HolatXato(DomainXato):
    """Obyektning joriy holatida bu amalni bajarib bo'lmaydi."""


class BandLoginXato(DomainXato):
    """Bunday login allaqachon mavjud."""


class AutentifikatsiyaXato(DomainXato):
    """Foydalanuvchi aniqlanmadi (login/parol yoki token noto'g'ri)."""


class RuxsatXato(DomainXato):
    """Foydalanuvchining bu amalga huquqi yo'q."""
