"""Ma'lumotlar bazasiga ulanish."""
from sqlalchemy import Engine, create_engine, event


def engine_yaratish(database_url: str) -> Engine:
    argumentlar: dict = {}
    sqlite = database_url.startswith("sqlite")
    if sqlite:
        argumentlar["connect_args"] = {"check_same_thread": False}
    engine = create_engine(database_url, **argumentlar)

    if sqlite:
        @event.listens_for(engine, "connect")
        def _tashqi_kalitlarni_yoqish(dbapi_ulanish, _record):
            # SQLite'da FOREIGN KEY cheklovlari standart holatda o'chiq turadi
            kursor = dbapi_ulanish.cursor()
            kursor.execute("PRAGMA foreign_keys=ON")
            kursor.close()

    return engine
