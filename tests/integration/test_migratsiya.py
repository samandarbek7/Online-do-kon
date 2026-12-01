from sqlalchemy import create_engine, inspect

from app.infrastructure import migratsiyalar
from app.infrastructure.orm_models import Base

JADVALLAR = {"mahsulotlar", "foydalanuvchilar", "buyurtmalar", "buyurtma_qatorlari"}


def _jadvallar(url: str) -> set[str]:
    engine = create_engine(url)
    try:
        return set(inspect(engine).get_table_names()) - {"alembic_version"}
    finally:
        engine.dispose()


def test_head_gacha_yangilash_jadvallarni_yaratadi(tmp_path):
    url = f"sqlite:///{tmp_path / 'm.db'}"
    migratsiyalar.yangilash(url)
    assert _jadvallar(url) == JADVALLAR


def test_orqaga_qaytarish(tmp_path):
    url = f"sqlite:///{tmp_path / 'm.db'}"
    migratsiyalar.yangilash(url)
    migratsiyalar.pasaytirish(url, "0001")
    assert _jadvallar(url) == {"mahsulotlar", "foydalanuvchilar"}
    migratsiyalar.pasaytirish(url, "base")
    assert _jadvallar(url) == set()


def test_qadamma_qadam_yangilash_mavjud_malumotni_saqlaydi(tmp_path):
    """0001 dan 0002 ga o'tganda eski qatorlar yo'qolmaydi, yangi ustun 0 bilan to'ladi."""
    url = f"sqlite:///{tmp_path / 'm.db'}"
    migratsiyalar.yangilash(url, "0001")
    engine = create_engine(url)
    with engine.begin() as ulanish:
        ulanish.exec_driver_sql("INSERT INTO mahsulotlar (nomi, narx) VALUES ('Eski mahsulot', 500)")
    migratsiyalar.yangilash(url, "0002")
    with engine.connect() as ulanish:
        qator = ulanish.exec_driver_sql("SELECT nomi, narx, qoldiq FROM mahsulotlar").one()
    engine.dispose()
    assert tuple(qator) == ("Eski mahsulot", 500, 0)


def test_migratsiyalar_orm_modellari_bilan_mos(tmp_path):
    url = f"sqlite:///{tmp_path / 'm.db'}"
    migratsiyalar.yangilash(url)
    engine = create_engine(url)
    tekshiruvchi = inspect(engine)
    for jadval in Base.metadata.sorted_tables:
        bazadagi = {u["name"] for u in tekshiruvchi.get_columns(jadval.name)}
        modeldagi = {u.name for u in jadval.columns}
        assert bazadagi == modeldagi, f"{jadval.name} jadvali ustunlari mos emas"
    engine.dispose()
