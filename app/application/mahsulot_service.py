"""Mahsulotlar bilan ishlash use-case'lari."""
from app.domain.exceptions import HolatXato, TopilmadiXato
from app.domain.models import Mahsulot
from app.domain.ports import UnitOfWorkFactory


class MahsulotService:
    def __init__(self, uow_factory: UnitOfWorkFactory):
        self._uow_factory = uow_factory

    def royxat(self, skip: int = 0, limit: int = 20) -> list[Mahsulot]:
        with self._uow_factory() as uow:
            return uow.mahsulotlar.royxat(skip, limit)

    def soni(self) -> int:
        with self._uow_factory() as uow:
            return uow.mahsulotlar.soni()

    def olish(self, mahsulot_id: int) -> Mahsulot:
        with self._uow_factory() as uow:
            mahsulot = uow.mahsulotlar.id_boyicha(mahsulot_id)
        if mahsulot is None:
            raise TopilmadiXato("Mahsulot topilmadi")
        return mahsulot

    def yaratish(self, nomi: str, narx: int, qoldiq: int = 0) -> Mahsulot:
        mahsulot = Mahsulot(None, nomi.strip(), narx, qoldiq)  # qoidalar shu yerda tekshiriladi
        with self._uow_factory() as uow:
            mahsulot = uow.mahsulotlar.qoshish(mahsulot)
            uow.commit()
        return mahsulot

    def yangilash(
        self,
        mahsulot_id: int,
        nomi: str | None = None,
        narx: int | None = None,
        qoldiq: int | None = None,
    ) -> Mahsulot:
        with self._uow_factory() as uow:
            mahsulot = uow.mahsulotlar.id_boyicha(mahsulot_id)
            if mahsulot is None:
                raise TopilmadiXato("Mahsulot topilmadi")
            if nomi is not None:
                mahsulot.nomi = nomi.strip()
            if narx is not None:
                mahsulot.narx = narx
            if qoldiq is not None:
                mahsulot.qoldiq = qoldiq
            mahsulot.tekshirish()
            mahsulot = uow.mahsulotlar.yangilash(mahsulot)
            uow.commit()
        return mahsulot

    def ochirish(self, mahsulot_id: int) -> None:
        with self._uow_factory() as uow:
            if uow.buyurtmalar.mahsulot_ishlatilgan(mahsulot_id):
                raise HolatXato("Mahsulot buyurtmalarda ishlatilgan, uni o'chirib bo'lmaydi")
            if not uow.mahsulotlar.ochirish(mahsulot_id):
                raise TopilmadiXato("Mahsulot topilmadi")
            uow.commit()
