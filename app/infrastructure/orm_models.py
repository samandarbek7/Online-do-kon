"""Ma'lumotlar bazasi jadvallari (SQLAlchemy ORM). Domen obyektlaridan alohida."""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class MahsulotORM(Base):
    __tablename__ = "mahsulotlar"

    id: Mapped[int] = mapped_column(primary_key=True)
    nomi: Mapped[str] = mapped_column(String(200))
    narx: Mapped[int] = mapped_column(Integer)
    qoldiq: Mapped[int] = mapped_column(Integer, default=0, server_default="0")


class FoydalanuvchiORM(Base):
    __tablename__ = "foydalanuvchilar"

    id: Mapped[int] = mapped_column(primary_key=True)
    login: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    parol_hash: Mapped[str] = mapped_column(String(255))
    rol: Mapped[str] = mapped_column(String(20), default="mijoz", server_default="mijoz")


class BuyurtmaORM(Base):
    __tablename__ = "buyurtmalar"

    id: Mapped[int] = mapped_column(primary_key=True)
    foydalanuvchi_id: Mapped[int] = mapped_column(ForeignKey("foydalanuvchilar.id"))
    holati: Mapped[str] = mapped_column(String(20), default="yangi", server_default="yangi")
    yaratilgan: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    qatorlar: Mapped[list["BuyurtmaQatoriORM"]] = relationship(
        back_populates="buyurtma",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="BuyurtmaQatoriORM.id",
    )


class BuyurtmaQatoriORM(Base):
    __tablename__ = "buyurtma_qatorlari"

    id: Mapped[int] = mapped_column(primary_key=True)
    buyurtma_id: Mapped[int] = mapped_column(ForeignKey("buyurtmalar.id", ondelete="CASCADE"))
    mahsulot_id: Mapped[int] = mapped_column(ForeignKey("mahsulotlar.id"))
    miqdor: Mapped[int] = mapped_column(Integer)
    narx: Mapped[int] = mapped_column(Integer)

    buyurtma: Mapped[BuyurtmaORM] = relationship(back_populates="qatorlar")
