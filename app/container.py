"""Kompozitsiya ildizi (composition root): barcha bog'liqliklar yagona joyda yig'iladi.

Boshqa hech bir joyda konkret sinflar (SQL, JWT, xotira) tanlanmaydi, shuning uchun
ularni almashtirish uchun faqat shu fayl o'zgartiriladi.
"""
from sqlalchemy.orm import sessionmaker

from app.application.auth_service import AuthService
from app.application.buyurtma_service import BuyurtmaService
from app.application.event_handlers import Statistika, hodisalarni_ulash
from app.application.mahsulot_service import MahsulotService
from app.config import Settings
from app.domain.ports import UnitOfWorkFactory
from app.infrastructure import metrics
from app.infrastructure.database import engine_yaratish
from app.infrastructure.event_bus import InProcessHodisaShinasi
from app.infrastructure.memory_repositories import MemoryStore, MemoryUnitOfWork
from app.infrastructure.repositories import SqlUnitOfWork
from app.infrastructure.security import JWTTokenXizmati, PBKDF2ParolHasher


class Container:
    def __init__(self, sozlamalar: Settings):
        self.sozlamalar = sozlamalar
        self.hodisalar = InProcessHodisaShinasi()
        self.statistika = Statistika()

        self.engine = None
        self.uow_factory: UnitOfWorkFactory
        if sozlamalar.storage == "memory":
            store = MemoryStore()
            self.uow_factory = lambda: MemoryUnitOfWork(store)
        else:
            self.engine = engine_yaratish(sozlamalar.database_url)
            session_factory = sessionmaker(self.engine, expire_on_commit=False)
            self.uow_factory = lambda: SqlUnitOfWork(session_factory)

        hasher = PBKDF2ParolHasher(sozlamalar.parol_iteratsiya)
        tokenlar = JWTTokenXizmati(sozlamalar.secret_key, sozlamalar.token_muddati_daqiqa)

        self.mahsulot_xizmati = MahsulotService(self.uow_factory)
        self.buyurtma_xizmati = BuyurtmaService(self.uow_factory, self.hodisalar)
        self.auth_xizmati = AuthService(self.uow_factory, hasher, tokenlar)

        hodisalarni_ulash(self.hodisalar, self.statistika)
        metrics.hodisalarni_kuzatish(self.hodisalar)

    def yopish(self) -> None:
        if self.engine is not None:
            self.engine.dispose()
