import pytest

from app.domain.exceptions import HolatXato, NotogriMalumotXato, QoldiqYetarliEmasXato
from app.domain.models import Buyurtma, BuyurtmaHolati, Mahsulot


class TestMahsulot:
    @pytest.mark.parametrize(
        "nomi, narx, qoldiq",
        [("", 100, 1), ("   ", 100, 1), ("Noutbuk", 0, 1), ("Noutbuk", -5, 1), ("Noutbuk", 100, -1)],
    )
    def test_notogri_malumot_rad_etiladi(self, nomi, narx, qoldiq):
        with pytest.raises(NotogriMalumotXato):
            Mahsulot(None, nomi, narx, qoldiq)

    def test_ombordan_chiqarish_qoldiqni_kamaytiradi(self):
        m = Mahsulot(1, "Noutbuk", 1000, 10)
        m.ombordan_chiqarish(3)
        assert m.qoldiq == 7

    def test_qoldiqdan_ortiq_chiqarib_bolmaydi(self):
        m = Mahsulot(1, "Noutbuk", 1000, 2)
        with pytest.raises(QoldiqYetarliEmasXato):
            m.ombordan_chiqarish(3)
        assert m.qoldiq == 2

    def test_nol_miqdor_rad_etiladi(self):
        with pytest.raises(NotogriMalumotXato):
            Mahsulot(1, "Noutbuk", 1000, 5).ombordan_chiqarish(0)

    def test_omborga_qaytarish(self):
        m = Mahsulot(1, "Noutbuk", 1000, 5)
        m.omborga_qaytarish(4)
        assert m.qoldiq == 9

    def test_qoldiq_kam(self):
        assert Mahsulot(1, "A", 10, 5).qoldiq_kam()
        assert not Mahsulot(1, "A", 10, 6).qoldiq_kam()


class TestBuyurtma:
    def _buyurtma(self) -> Buyurtma:
        b = Buyurtma(None, foydalanuvchi_id=1)
        b.qator_qoshish(1, 2, 1000)
        b.qator_qoshish(2, 1, 500)
        return b

    def test_jami_summa(self):
        assert self._buyurtma().jami_summa == 2500

    def test_yangi_holat(self):
        assert self._buyurtma().holati == BuyurtmaHolati.YANGI

    def test_tolash(self):
        b = self._buyurtma()
        b.tolash()
        assert b.holati == BuyurtmaHolati.TOLANGAN

    def test_tolangan_buyurtmani_bekor_qilib_bolmaydi(self):
        b = self._buyurtma()
        b.tolash()
        with pytest.raises(HolatXato):
            b.bekor_qilish()

    def test_ikki_marta_tolab_bolmaydi(self):
        b = self._buyurtma()
        b.tolash()
        with pytest.raises(HolatXato):
            b.tolash()

    def test_nol_miqdorli_qator_rad_etiladi(self):
        with pytest.raises(NotogriMalumotXato):
            Buyurtma(None, 1).qator_qoshish(1, 0, 100)
