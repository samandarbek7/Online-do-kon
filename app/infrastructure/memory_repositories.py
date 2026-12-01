"""Repozitoriyalarning xotiradagi (in-memory) amalga oshirilishi.

Ma'lumotlar bazasisiz tez sinash va L3/L4 bosqichidagi oddiy variant uchun.
Port o'zgarmagani uchun xizmatlar bu yerga ham, SQL'ga ham bir xil ishlaydi.
"""
import copy
from dataclasses import dataclass, field

from app.domain.models import Buyurtma, Foydalanuvchi, Mahsulot
from app.domain.ports import (
    BuyurtmaRepository,
    FoydalanuvchiRepository,
    MahsulotRepository,
    UnitOfWork,
)


@dataclass
class MemoryStore:
    mahsulotlar: dict[int, Mahsulot] = field(default_factory=dict)
    buyurtmalar: dict[int, Buyurtma] = field(default_factory=dict)
    foydalanuvchilar: dict[int, Foydalanuvchi] = field(default_factory=dict)
    hisoblagich: dict[str, int] = field(default_factory=lambda: {"m": 0, "b": 0, "f": 0})

    def keyingi_id(self, kalit: str) -> int:
        self.hisoblagich[kalit] += 1
        return self.hisoblagich[kalit]


class MemoryMahsulotRepository(MahsulotRepository):
    def __init__(self, store: MemoryStore):
        self._s = store

    def royxat(self, skip: int = 0, limit: int = 20) -> list[Mahsulot]:
        hammasi = sorted(self._s.mahsulotlar.values(), key=lambda m: m.id)
        return copy.deepcopy(hammasi[skip : skip + limit])

    def id_boyicha(self, mahsulot_id: int) -> Mahsulot | None:
        m = self._s.mahsulotlar.get(mahsulot_id)
        return copy.deepcopy(m) if m else None

    def qoshish(self, mahsulot: Mahsulot) -> Mahsulot:
        m = copy.deepcopy(mahsulot)
        m.id = self._s.keyingi_id("m")
        self._s.mahsulotlar[m.id] = m
        return copy.deepcopy(m)

    def yangilash(self, mahsulot: Mahsulot) -> Mahsulot:
        self._s.mahsulotlar[mahsulot.id] = copy.deepcopy(mahsulot)
        return copy.deepcopy(mahsulot)

    def ochirish(self, mahsulot_id: int) -> bool:
        return self._s.mahsulotlar.pop(mahsulot_id, None) is not None

    def soni(self) -> int:
        return len(self._s.mahsulotlar)


class MemoryBuyurtmaRepository(BuyurtmaRepository):
    def __init__(self, store: MemoryStore):
        self._s = store

    def qoshish(self, buyurtma: Buyurtma) -> Buyurtma:
        b = copy.deepcopy(buyurtma)
        b.id = self._s.keyingi_id("b")
        self._s.buyurtmalar[b.id] = b
        return copy.deepcopy(b)

    def id_boyicha(self, buyurtma_id: int) -> Buyurtma | None:
        b = self._s.buyurtmalar.get(buyurtma_id)
        return copy.deepcopy(b) if b else None

    def foydalanuvchi_boyicha(
        self, foydalanuvchi_id: int, skip: int = 0, limit: int = 20
    ) -> list[Buyurtma]:
        mos = [b for b in self._s.buyurtmalar.values() if b.foydalanuvchi_id == foydalanuvchi_id]
        mos.sort(key=lambda b: b.id)
        return copy.deepcopy(mos[skip : skip + limit])

    def hammasi(self, skip: int = 0, limit: int = 20) -> list[Buyurtma]:
        hammasi = sorted(self._s.buyurtmalar.values(), key=lambda b: b.id)
        return copy.deepcopy(hammasi[skip : skip + limit])

    def yangilash(self, buyurtma: Buyurtma) -> Buyurtma:
        self._s.buyurtmalar[buyurtma.id] = copy.deepcopy(buyurtma)
        return copy.deepcopy(buyurtma)

    def mahsulot_ishlatilgan(self, mahsulot_id: int) -> bool:
        return any(
            q.mahsulot_id == mahsulot_id for b in self._s.buyurtmalar.values() for q in b.qatorlar
        )


class MemoryFoydalanuvchiRepository(FoydalanuvchiRepository):
    def __init__(self, store: MemoryStore):
        self._s = store

    def qoshish(self, foydalanuvchi: Foydalanuvchi) -> Foydalanuvchi:
        f = copy.deepcopy(foydalanuvchi)
        f.id = self._s.keyingi_id("f")
        self._s.foydalanuvchilar[f.id] = f
        return copy.deepcopy(f)

    def login_boyicha(self, login: str) -> Foydalanuvchi | None:
        for f in self._s.foydalanuvchilar.values():
            if f.login == login:
                return copy.deepcopy(f)
        return None

    def id_boyicha(self, foydalanuvchi_id: int) -> Foydalanuvchi | None:
        f = self._s.foydalanuvchilar.get(foydalanuvchi_id)
        return copy.deepcopy(f) if f else None


class MemoryUnitOfWork(UnitOfWork):
    """Kirishda xotira nusxasi olinadi, rollback bo'lsa shu nusxaga qaytariladi."""

    def __init__(self, store: MemoryStore):
        self._store = store
        self._nusxa: dict | None = None
        self._saqlandi = False

    def __enter__(self) -> "MemoryUnitOfWork":
        self._nusxa = copy.deepcopy(self._store.__dict__)
        self._saqlandi = False
        self.mahsulotlar = MemoryMahsulotRepository(self._store)
        self.buyurtmalar = MemoryBuyurtmaRepository(self._store)
        self.foydalanuvchilar = MemoryFoydalanuvchiRepository(self._store)
        return self

    def commit(self) -> None:
        self._saqlandi = True

    def rollback(self) -> None:
        self._store.__dict__.update(copy.deepcopy(self._nusxa))

    def yopish(self) -> None:
        if not self._saqlandi:  # commit qilinmagan o'zgarishlar bekor qilinadi
            self.rollback()
