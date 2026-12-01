"""Ilova sozlamalari. Qiymatlar muhit o'zgaruvchilaridan (environment) o'qiladi."""
import os
from dataclasses import dataclass


def _bool(nom: str, standart: bool) -> bool:
    qiymat = os.getenv(nom)
    if qiymat is None:
        return standart
    return qiymat.strip().lower() in {"1", "true", "ha", "yes"}


@dataclass(frozen=True)
class Settings:
    app_nomi: str = "Online do'kon"
    versiya: str = "1.0.0"
    # "sql" (SQLite/PostgreSQL) yoki "memory" (faqat xotirada)
    storage: str = "sql"
    database_url: str = "sqlite:///./dokon.db"
    secret_key: str = "dev-secret-key-change-me-in-production-please"
    token_muddati_daqiqa: int = 60
    parol_iteratsiya: int = 200_000
    log_daraja: str = "INFO"
    log_format: str = "json"  # "json" yoki "matn"
    avto_migratsiya: bool = True
    admin_yaratish: bool = True
    admin_login: str = "admin"
    admin_parol: str = "admin123"
    demo_mahsulotlar: bool = True

    @classmethod
    def muhitdan(cls) -> "Settings":
        """Muhit o'zgaruvchilari bo'yicha sozlamalarni yig'adi."""
        d = cls()
        return cls(
            storage=os.getenv("STORAGE", d.storage),
            database_url=os.getenv("DATABASE_URL", d.database_url),
            secret_key=os.getenv("SECRET_KEY", d.secret_key),
            token_muddati_daqiqa=int(os.getenv("TOKEN_MUDDATI_DAQIQA", d.token_muddati_daqiqa)),
            log_daraja=os.getenv("LOG_DARAJA", d.log_daraja),
            log_format=os.getenv("LOG_FORMAT", d.log_format),
            avto_migratsiya=_bool("AVTO_MIGRATSIYA", d.avto_migratsiya),
            admin_yaratish=_bool("ADMIN_YARATISH", d.admin_yaratish),
            admin_login=os.getenv("ADMIN_LOGIN", d.admin_login),
            admin_parol=os.getenv("ADMIN_PAROL", d.admin_parol),
            demo_mahsulotlar=_bool("DEMO_MAHSULOTLAR", d.demo_mahsulotlar),
        )
