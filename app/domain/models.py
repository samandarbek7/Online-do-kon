"""Predmet sohasi obyektlari (entity). Faqat Python standart kutubxonasi ishlatiladi."""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum

from app.domain.exceptions import (
    HolatXato,
    NotogriMalumotXato,
    QoldiqYetarliEmasXato,
)

QOLDIQ_CHEGARASI = 5


class Rol(str, Enum):
    MIJOZ = "mijoz"
    ADMIN = "admin"


class BuyurtmaHolati(str, Enum):
    YANGI = "yangi"
    TOLANGAN = "tolangan"
    BEKOR_QILINGAN = "bekor_qilingan"


@dataclass
class Mahsulot:
    id: int | None
    nomi: str
    narx: int
    qoldiq: int = 0

    def __post_init__(self) -> None:
        self.tekshirish()

    def tekshirish(self) -> None:
        if not self.nomi or not self.nomi.strip():
            raise NotogriMalumotXato("Mahsulot nomi bo'sh bo'lishi mumkin emas")
        if self.narx <= 0:
            raise NotogriMalumotXato("Narx noldan katta bo'lishi kerak")
        if self.qoldiq < 0:
            raise NotogriMalumotXato("Qoldiq manfiy bo'lishi mumkin emas")

    def ombordan_chiqarish(self, miqdor: int) -> None:
        if miqdor <= 0:
            raise NotogriMalumotXato("Miqdor noldan katta bo'lishi kerak")
        if miqdor > self.qoldiq:
            raise QoldiqYetarliEmasXato(
                f"'{self.nomi}' uchun qoldiq yetarli emas (mavjud: {self.qoldiq}, kerak: {miqdor})"
            )
        self.qoldiq -= miqdor

    def omborga_qaytarish(self, miqdor: int) -> None:
        if miqdor <= 0:
            raise NotogriMalumotXato("Miqdor noldan katta bo'lishi kerak")
        self.qoldiq += miqdor

    def qoldiq_kam(self) -> bool:
        return self.qoldiq <= QOLDIQ_CHEGARASI


@dataclass
class BuyurtmaQatori:
    mahsulot_id: int
    miqdor: int
    narx: int  # buyurtma berilgan paytdagi narx

    @property
    def summa(self) -> int:
        return self.miqdor * self.narx


@dataclass
class Buyurtma:
    id: int | None
    foydalanuvchi_id: int
    qatorlar: list[BuyurtmaQatori] = field(default_factory=list)
    holati: BuyurtmaHolati = BuyurtmaHolati.YANGI
    yaratilgan: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    @property
    def jami_summa(self) -> int:
        return sum(q.summa for q in self.qatorlar)

    def qator_qoshish(self, mahsulot_id: int, miqdor: int, narx: int) -> None:
        if miqdor <= 0:
            raise NotogriMalumotXato("Miqdor noldan katta bo'lishi kerak")
        self.qatorlar.append(BuyurtmaQatori(mahsulot_id, miqdor, narx))

    def tolash(self) -> None:
        if self.holati != BuyurtmaHolati.YANGI:
            raise HolatXato(f"'{self.holati.value}' holatidagi buyurtmani to'lab bo'lmaydi")
        self.holati = BuyurtmaHolati.TOLANGAN

    def bekor_qilish(self) -> None:
        if self.holati != BuyurtmaHolati.YANGI:
            raise HolatXato(f"'{self.holati.value}' holatidagi buyurtmani bekor qilib bo'lmaydi")
        self.holati = BuyurtmaHolati.BEKOR_QILINGAN


@dataclass
class Foydalanuvchi:
    id: int | None
    login: str
    parol_hash: str
    rol: Rol = Rol.MIJOZ
