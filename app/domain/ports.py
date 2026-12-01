"""Portlar: domen va ilova qatlami tashqi dunyodan talab qiladigan interfeyslar.

Ularni infrastruktura qatlami amalga oshiradi (SQL, xotira, JWT va hokazo).
Shu tufayli biznes mantiq ma'lumotlar bazasi yoki freymvorkka bog'lanib qolmaydi.
"""
from abc import ABC, abstractmethod
from collections.abc import Callable

from app.domain.events import Hodisa
from app.domain.models import Buyurtma, Foydalanuvchi, Mahsulot


class MahsulotRepository(ABC):
    @abstractmethod
    def royxat(self, skip: int = 0, limit: int = 20) -> list[Mahsulot]: ...

    @abstractmethod
    def id_boyicha(self, mahsulot_id: int) -> Mahsulot | None: ...

    @abstractmethod
    def qoshish(self, mahsulot: Mahsulot) -> Mahsulot: ...

    @abstractmethod
    def yangilash(self, mahsulot: Mahsulot) -> Mahsulot: ...

    @abstractmethod
    def ochirish(self, mahsulot_id: int) -> bool: ...

    @abstractmethod
    def soni(self) -> int: ...


class BuyurtmaRepository(ABC):
    @abstractmethod
    def qoshish(self, buyurtma: Buyurtma) -> Buyurtma: ...

    @abstractmethod
    def id_boyicha(self, buyurtma_id: int) -> Buyurtma | None: ...

    @abstractmethod
    def foydalanuvchi_boyicha(
        self, foydalanuvchi_id: int, skip: int = 0, limit: int = 20
    ) -> list[Buyurtma]: ...

    @abstractmethod
    def hammasi(self, skip: int = 0, limit: int = 20) -> list[Buyurtma]: ...

    @abstractmethod
    def yangilash(self, buyurtma: Buyurtma) -> Buyurtma: ...

    @abstractmethod
    def mahsulot_ishlatilgan(self, mahsulot_id: int) -> bool: ...


class FoydalanuvchiRepository(ABC):
    @abstractmethod
    def qoshish(self, foydalanuvchi: Foydalanuvchi) -> Foydalanuvchi: ...

    @abstractmethod
    def login_boyicha(self, login: str) -> Foydalanuvchi | None: ...

    @abstractmethod
    def id_boyicha(self, foydalanuvchi_id: int) -> Foydalanuvchi | None: ...


class UnitOfWork(ABC):
    """Ish birligi: bir nechta repozitoriya amalini bitta tranzaksiyaga birlashtiradi.

    `with` blokidan xato bilan chiqilsa, o'zgarishlar avtomatik bekor qilinadi (rollback).
    O'zgarishlar faqat `commit()` chaqirilganda saqlanadi.
    """

    mahsulotlar: MahsulotRepository
    buyurtmalar: BuyurtmaRepository
    foydalanuvchilar: FoydalanuvchiRepository

    def __enter__(self) -> "UnitOfWork":
        return self

    def __exit__(self, xato_turi, xato, izi) -> None:
        if xato_turi is not None:
            self.rollback()
        self.yopish()

    @abstractmethod
    def commit(self) -> None: ...

    @abstractmethod
    def rollback(self) -> None: ...

    @abstractmethod
    def yopish(self) -> None: ...


UnitOfWorkFactory = Callable[[], UnitOfWork]


class ParolHasher(ABC):
    @abstractmethod
    def hash(self, parol: str) -> str: ...

    @abstractmethod
    def tekshirish(self, parol: str, hash_qiymat: str) -> bool: ...


class TokenXizmati(ABC):
    @abstractmethod
    def yaratish(self, foydalanuvchi_id: int, rol: str) -> str: ...

    @abstractmethod
    def oqish(self, token: str) -> dict:
        """Tokenni tekshiradi. Yaroqsiz bo'lsa AutentifikatsiyaXato ko'taradi."""


class HodisaShinasi(ABC):
    """Hodisalar shinasi (event bus): nashr qiluvchi va obunachilarni bir-biridan ajratadi."""

    @abstractmethod
    def obuna(self, hodisa_turi: type[Hodisa], ishlovchi: Callable[[Hodisa], None]) -> None: ...

    @abstractmethod
    def chiqarish(self, hodisa: Hodisa) -> None: ...
