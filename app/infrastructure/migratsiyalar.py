"""Alembic migratsiyalarini dastur ichidan ishga tushirish."""
from pathlib import Path

from alembic import command
from alembic.config import Config

ILDIZ = Path(__file__).resolve().parents[2]


def konfiguratsiya(database_url: str) -> Config:
    cfg = Config(str(ILDIZ / "alembic.ini"))
    cfg.set_main_option("script_location", str(ILDIZ / "migrations"))
    cfg.set_main_option("sqlalchemy.url", database_url.replace("%", "%%"))
    return cfg


def yangilash(database_url: str, nishon: str = "head") -> None:
    command.upgrade(konfiguratsiya(database_url), nishon)


def pasaytirish(database_url: str, nishon: str = "base") -> None:
    command.downgrade(konfiguratsiya(database_url), nishon)
