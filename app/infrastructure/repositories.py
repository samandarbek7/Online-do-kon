"""Repozitoriyalarning SQLAlchemy asosidagi amalga oshirilishi va SQL ish birligi."""
from datetime import timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker

from app.domain.models import (
    Buyurtma,
    BuyurtmaHolati,
    BuyurtmaQatori,
    Foydalanuvchi,
    Mahsulot,
    Rol,
)
from app.domain.ports import (
    BuyurtmaRepository,
    FoydalanuvchiRepository,
    MahsulotRepository,
    UnitOfWork,
)
from app.infrastructure.orm_models import (
    BuyurtmaORM,
    BuyurtmaQatoriORM,
    FoydalanuvchiORM,
    MahsulotORM,
)


def _mahsulot_domenga(orm: MahsulotORM) -> Mahsulot:
    return Mahsulot(orm.id, orm.nomi, orm.narx, orm.qoldiq)


def _buyurtma_domenga(orm: BuyurtmaORM) -> Buyurtma:
    yaratilgan = orm.yaratilgan
    if yaratilgan.tzinfo is None:  # SQLite vaqt zonasini saqlamaydi
        yaratilgan = yaratilgan.replace(tzinfo=timezone.utc)
    return Buyurtma(
        id=orm.id,
        foydalanuvchi_id=orm.foydalanuvchi_id,
        qatorlar=[BuyurtmaQatori(q.mahsulot_id, q.miqdor, q.narx) for q in orm.qatorlar],
        holati=BuyurtmaHolati(orm.holati),
        yaratilgan=yaratilgan,
    )


def _foydalanuvchi_domenga(orm: FoydalanuvchiORM) -> Foydalanuvchi:
    return Foydalanuvchi(orm.id, orm.login, orm.parol_hash, Rol(orm.rol))


class SqlMahsulotRepository(MahsulotRepository):
    def __init__(self, session: Session):
        self._session = session

    def royxat(self, skip: int = 0, limit: int = 20) -> list[Mahsulot]:
        sorov = select(MahsulotORM).order_by(MahsulotORM.id).offset(skip).limit(limit)
        return [_mahsulot_domenga(m) for m in self._session.scalars(sorov)]

    def id_boyicha(self, mahsulot_id: int) -> Mahsulot | None:
        orm = self._session.get(MahsulotORM, mahsulot_id)
        return _mahsulot_domenga(orm) if orm else None

    def qoshish(self, mahsulot: Mahsulot) -> Mahsulot:
        orm = MahsulotORM(nomi=mahsulot.nomi, narx=mahsulot.narx, qoldiq=mahsulot.qoldiq)
        self._session.add(orm)
        self._session.flush()
        return _mahsulot_domenga(orm)

    def yangilash(self, mahsulot: Mahsulot) -> Mahsulot:
        orm = self._session.get(MahsulotORM, mahsulot.id)
        orm.nomi, orm.narx, orm.qoldiq = mahsulot.nomi, mahsulot.narx, mahsulot.qoldiq
        self._session.flush()
        return _mahsulot_domenga(orm)

    def ochirish(self, mahsulot_id: int) -> bool:
        orm = self._session.get(MahsulotORM, mahsulot_id)
        if orm is None:
            return False
        self._session.delete(orm)
        self._session.flush()
        return True

    def soni(self) -> int:
        return self._session.scalar(select(func.count()).select_from(MahsulotORM)) or 0


class SqlBuyurtmaRepository(BuyurtmaRepository):
    def __init__(self, session: Session):
        self._session = session

    def qoshish(self, buyurtma: Buyurtma) -> Buyurtma:
        orm = BuyurtmaORM(
            foydalanuvchi_id=buyurtma.foydalanuvchi_id,
            holati=buyurtma.holati.value,
            yaratilgan=buyurtma.yaratilgan,
            qatorlar=[
                BuyurtmaQatoriORM(mahsulot_id=q.mahsulot_id, miqdor=q.miqdor, narx=q.narx)
                for q in buyurtma.qatorlar
            ],
        )
        self._session.add(orm)
        self._session.flush()
        return _buyurtma_domenga(orm)

    def id_boyicha(self, buyurtma_id: int) -> Buyurtma | None:
        orm = self._session.get(BuyurtmaORM, buyurtma_id)
        return _buyurtma_domenga(orm) if orm else None

    def foydalanuvchi_boyicha(
        self, foydalanuvchi_id: int, skip: int = 0, limit: int = 20
    ) -> list[Buyurtma]:
        sorov = (
            select(BuyurtmaORM)
            .where(BuyurtmaORM.foydalanuvchi_id == foydalanuvchi_id)
            .order_by(BuyurtmaORM.id)
            .offset(skip)
            .limit(limit)
        )
        return [_buyurtma_domenga(b) for b in self._session.scalars(sorov)]

    def hammasi(self, skip: int = 0, limit: int = 20) -> list[Buyurtma]:
        sorov = select(BuyurtmaORM).order_by(BuyurtmaORM.id).offset(skip).limit(limit)
        return [_buyurtma_domenga(b) for b in self._session.scalars(sorov)]

    def yangilash(self, buyurtma: Buyurtma) -> Buyurtma:
        orm = self._session.get(BuyurtmaORM, buyurtma.id)
        orm.holati = buyurtma.holati.value
        self._session.flush()
        return _buyurtma_domenga(orm)

    def mahsulot_ishlatilgan(self, mahsulot_id: int) -> bool:
        sorov = (
            select(func.count())
            .select_from(BuyurtmaQatoriORM)
            .where(BuyurtmaQatoriORM.mahsulot_id == mahsulot_id)
        )
        return (self._session.scalar(sorov) or 0) > 0


class SqlFoydalanuvchiRepository(FoydalanuvchiRepository):
    def __init__(self, session: Session):
        self._session = session

    def qoshish(self, foydalanuvchi: Foydalanuvchi) -> Foydalanuvchi:
        orm = FoydalanuvchiORM(
            login=foydalanuvchi.login,
            parol_hash=foydalanuvchi.parol_hash,
            rol=foydalanuvchi.rol.value,
        )
        self._session.add(orm)
        self._session.flush()
        return _foydalanuvchi_domenga(orm)

    def login_boyicha(self, login: str) -> Foydalanuvchi | None:
        orm = self._session.scalar(select(FoydalanuvchiORM).where(FoydalanuvchiORM.login == login))
        return _foydalanuvchi_domenga(orm) if orm else None

    def id_boyicha(self, foydalanuvchi_id: int) -> Foydalanuvchi | None:
        orm = self._session.get(FoydalanuvchiORM, foydalanuvchi_id)
        return _foydalanuvchi_domenga(orm) if orm else None


class SqlUnitOfWork(UnitOfWork):
    """Bitta sessiya = bitta tranzaksiya."""

    def __init__(self, session_factory: sessionmaker):
        self._session_factory = session_factory
        self._session: Session | None = None

    def __enter__(self) -> "SqlUnitOfWork":
        self._session = self._session_factory()
        self.mahsulotlar = SqlMahsulotRepository(self._session)
        self.buyurtmalar = SqlBuyurtmaRepository(self._session)
        self.foydalanuvchilar = SqlFoydalanuvchiRepository(self._session)
        return self

    def commit(self) -> None:
        self._session.commit()

    def rollback(self) -> None:
        self._session.rollback()

    def yopish(self) -> None:
        self._session.close()
