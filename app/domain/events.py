"""Domen hodisalari: tizimda ro'y bergan muhim voqealar (o'zgarmas obyektlar)."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Hodisa:
    """Barcha hodisalarning asosiy sinfi."""


@dataclass(frozen=True)
class BuyurtmaYaratildi(Hodisa):
    buyurtma_id: int
    foydalanuvchi_id: int
    jami_summa: int


@dataclass(frozen=True)
class BuyurtmaTolandi(Hodisa):
    buyurtma_id: int
    jami_summa: int


@dataclass(frozen=True)
class BuyurtmaBekorQilindi(Hodisa):
    buyurtma_id: int


@dataclass(frozen=True)
class QoldiqKamaydi(Hodisa):
    mahsulot_id: int
    nomi: str
    qoldiq: int
