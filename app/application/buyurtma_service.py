"""Buyurtmalar bilan ishlash use-case'lari.

Buyurtma yaratish bitta tranzaksiyada bajariladi: ombor qoldig'ini kamaytirish va
buyurtmani saqlash yo yaxlit bajariladi, yo umuman bajarilmaydi.
"""
from app.domain.events import (
    BuyurtmaBekorQilindi,
    BuyurtmaTolandi,
    BuyurtmaYaratildi,
    Hodisa,
    QoldiqKamaydi,
)
from app.domain.exceptions import NotogriMalumotXato, RuxsatXato, TopilmadiXato
from app.domain.models import Buyurtma, Foydalanuvchi, Rol
from app.domain.ports import HodisaShinasi, UnitOfWorkFactory


class BuyurtmaService:
    def __init__(self, uow_factory: UnitOfWorkFactory, hodisalar: HodisaShinasi):
        self._uow_factory = uow_factory
        self._hodisalar = hodisalar

    def yaratish(self, foydalanuvchi_id: int, qatorlar: list[tuple[int, int]]) -> Buyurtma:
        if not qatorlar:
            raise NotogriMalumotXato("Buyurtma bo'sh bo'lishi mumkin emas")

        yangi_hodisalar: list[Hodisa] = []
        with self._uow_factory() as uow:
            buyurtma = Buyurtma(None, foydalanuvchi_id)
            for mahsulot_id, miqdor in qatorlar:
                mahsulot = uow.mahsulotlar.id_boyicha(mahsulot_id)
                if mahsulot is None:
                    raise TopilmadiXato(f"Mahsulot topilmadi (id={mahsulot_id})")
                mahsulot.ombordan_chiqarish(miqdor)
                uow.mahsulotlar.yangilash(mahsulot)
                buyurtma.qator_qoshish(mahsulot_id, miqdor, mahsulot.narx)
                if mahsulot.qoldiq_kam():
                    yangi_hodisalar.append(QoldiqKamaydi(mahsulot.id, mahsulot.nomi, mahsulot.qoldiq))
            buyurtma = uow.buyurtmalar.qoshish(buyurtma)
            uow.commit()

        # Hodisalar faqat tranzaksiya muvaffaqiyatli yakunlangandan keyin chiqariladi.
        self._hodisalar.chiqarish(
            BuyurtmaYaratildi(buyurtma.id, buyurtma.foydalanuvchi_id, buyurtma.jami_summa)
        )
        for hodisa in yangi_hodisalar:
            self._hodisalar.chiqarish(hodisa)
        return buyurtma

    def olish(self, buyurtma_id: int, foydalanuvchi: Foydalanuvchi) -> Buyurtma:
        with self._uow_factory() as uow:
            buyurtma = uow.buyurtmalar.id_boyicha(buyurtma_id)
        if buyurtma is None:
            raise TopilmadiXato("Buyurtma topilmadi")
        self._kirish_tekshirish(buyurtma, foydalanuvchi)
        return buyurtma

    def royxat(self, foydalanuvchi: Foydalanuvchi, skip: int = 0, limit: int = 20) -> list[Buyurtma]:
        with self._uow_factory() as uow:
            if foydalanuvchi.rol == Rol.ADMIN:
                return uow.buyurtmalar.hammasi(skip, limit)
            return uow.buyurtmalar.foydalanuvchi_boyicha(foydalanuvchi.id, skip, limit)

    def tolash(self, buyurtma_id: int, foydalanuvchi: Foydalanuvchi) -> Buyurtma:
        with self._uow_factory() as uow:
            buyurtma = uow.buyurtmalar.id_boyicha(buyurtma_id)
            if buyurtma is None:
                raise TopilmadiXato("Buyurtma topilmadi")
            self._kirish_tekshirish(buyurtma, foydalanuvchi)
            buyurtma.tolash()
            buyurtma = uow.buyurtmalar.yangilash(buyurtma)
            uow.commit()
        self._hodisalar.chiqarish(BuyurtmaTolandi(buyurtma.id, buyurtma.jami_summa))
        return buyurtma

    def bekor_qilish(self, buyurtma_id: int, foydalanuvchi: Foydalanuvchi) -> Buyurtma:
        with self._uow_factory() as uow:
            buyurtma = uow.buyurtmalar.id_boyicha(buyurtma_id)
            if buyurtma is None:
                raise TopilmadiXato("Buyurtma topilmadi")
            self._kirish_tekshirish(buyurtma, foydalanuvchi)
            buyurtma.bekor_qilish()
            for qator in buyurtma.qatorlar:  # mahsulotlarni omborga qaytaramiz
                mahsulot = uow.mahsulotlar.id_boyicha(qator.mahsulot_id)
                if mahsulot is not None:
                    mahsulot.omborga_qaytarish(qator.miqdor)
                    uow.mahsulotlar.yangilash(mahsulot)
            buyurtma = uow.buyurtmalar.yangilash(buyurtma)
            uow.commit()
        self._hodisalar.chiqarish(BuyurtmaBekorQilindi(buyurtma.id))
        return buyurtma

    @staticmethod
    def _kirish_tekshirish(buyurtma: Buyurtma, foydalanuvchi: Foydalanuvchi) -> None:
        if foydalanuvchi.rol != Rol.ADMIN and buyurtma.foydalanuvchi_id != foydalanuvchi.id:
            raise RuxsatXato("Bu buyurtma sizga tegishli emas")
