"""Xizmatlar birlik testlari: ma'lumotlar bazasisiz, xotiradagi repozitoriyalar bilan.

Port/adapter yondashuvi tufayli bir xil xizmat kodi xotirada ham, SQL'da ham ishlaydi.
"""
import pytest

from app.application.auth_service import AuthService
from app.application.buyurtma_service import BuyurtmaService
from app.application.mahsulot_service import MahsulotService
from app.domain.events import (
    BuyurtmaBekorQilindi,
    BuyurtmaTolandi,
    BuyurtmaYaratildi,
    QoldiqKamaydi,
)
from app.domain.exceptions import (
    AutentifikatsiyaXato,
    BandLoginXato,
    HolatXato,
    NotogriMalumotXato,
    QoldiqYetarliEmasXato,
    RuxsatXato,
    TopilmadiXato,
)
from app.domain.models import BuyurtmaHolati, Rol
from app.infrastructure.event_bus import InProcessHodisaShinasi
from app.infrastructure.memory_repositories import MemoryStore, MemoryUnitOfWork
from app.infrastructure.security import JWTTokenXizmati, PBKDF2ParolHasher


@pytest.fixture
def uow_factory():
    store = MemoryStore()
    return lambda: MemoryUnitOfWork(store)


@pytest.fixture
def shina():
    return InProcessHodisaShinasi()


@pytest.fixture
def hodisalar(shina):
    """Chiqarilgan barcha hodisalarni yig'ib boradigan ro'yxat."""
    yigilgan = []
    for tur in (BuyurtmaYaratildi, BuyurtmaTolandi, BuyurtmaBekorQilindi, QoldiqKamaydi):
        shina.obuna(tur, yigilgan.append)
    return yigilgan


@pytest.fixture
def mahsulotlar(uow_factory):
    return MahsulotService(uow_factory)


@pytest.fixture
def buyurtmalar(uow_factory, shina):
    return BuyurtmaService(uow_factory, shina)


@pytest.fixture
def auth(uow_factory):
    return AuthService(uow_factory, PBKDF2ParolHasher(1000), JWTTokenXizmati("k" * 40))


@pytest.fixture
def mijoz(auth):
    return auth.royxatdan_otkazish("mijoz1", "maxfiy123")


@pytest.fixture
def admin(auth):
    return auth.royxatdan_otkazish("admin", "admin123", Rol.ADMIN)


class TestMahsulotService:
    def test_yaratish_va_olish(self, mahsulotlar):
        m = mahsulotlar.yaratish("  Noutbuk ", 1000, 5)
        assert m.id == 1
        assert mahsulotlar.olish(1).nomi == "Noutbuk"

    def test_topilmadi(self, mahsulotlar):
        with pytest.raises(TopilmadiXato):
            mahsulotlar.olish(99)

    def test_notogri_malumot(self, mahsulotlar):
        with pytest.raises(NotogriMalumotXato):
            mahsulotlar.yaratish("Noutbuk", 0)

    def test_qisman_yangilash(self, mahsulotlar):
        mahsulotlar.yaratish("Noutbuk", 1000, 5)
        m = mahsulotlar.yangilash(1, narx=1200)
        assert (m.nomi, m.narx, m.qoldiq) == ("Noutbuk", 1200, 5)

    def test_notogri_yangilash_saqlanmaydi(self, mahsulotlar):
        mahsulotlar.yaratish("Noutbuk", 1000, 5)
        with pytest.raises(NotogriMalumotXato):
            mahsulotlar.yangilash(1, narx=-1)
        assert mahsulotlar.olish(1).narx == 1000

    def test_ochirish(self, mahsulotlar):
        mahsulotlar.yaratish("Noutbuk", 1000)
        mahsulotlar.ochirish(1)
        assert mahsulotlar.soni() == 0

    def test_mavjud_bolmagan_mahsulotni_ochirish(self, mahsulotlar):
        with pytest.raises(TopilmadiXato):
            mahsulotlar.ochirish(5)

    def test_sahifalash(self, mahsulotlar):
        for i in range(5):
            mahsulotlar.yaratish(f"M{i}", 100 + i)
        assert [m.nomi for m in mahsulotlar.royxat(skip=1, limit=2)] == ["M1", "M2"]


class TestBuyurtmaService:
    def test_buyurtma_qoldiqni_kamaytiradi(self, mahsulotlar, buyurtmalar, mijoz, hodisalar):
        mahsulotlar.yaratish("Noutbuk", 1000, 10)
        b = buyurtmalar.yaratish(mijoz.id, [(1, 3)])
        assert b.jami_summa == 3000
        assert b.holati == BuyurtmaHolati.YANGI
        assert mahsulotlar.olish(1).qoldiq == 7
        assert any(isinstance(h, BuyurtmaYaratildi) for h in hodisalar)

    def test_yetarli_bolmagan_qoldiq_tranzaksiyani_bekor_qiladi(
        self, mahsulotlar, buyurtmalar, mijoz, hodisalar
    ):
        mahsulotlar.yaratish("Noutbuk", 1000, 10)
        mahsulotlar.yaratish("Sichqoncha", 100, 1)
        # Birinchi qator o'tadi, ikkinchisi xato beradi: birinchisi ham bekor bo'lishi kerak
        with pytest.raises(QoldiqYetarliEmasXato):
            buyurtmalar.yaratish(mijoz.id, [(1, 2), (2, 5)])
        assert mahsulotlar.olish(1).qoldiq == 10
        assert mahsulotlar.olish(2).qoldiq == 1
        assert buyurtmalar.royxat(mijoz) == []
        assert hodisalar == []

    def test_mavjud_bolmagan_mahsulot(self, buyurtmalar, mijoz):
        with pytest.raises(TopilmadiXato):
            buyurtmalar.yaratish(mijoz.id, [(42, 1)])

    def test_bosh_buyurtma(self, buyurtmalar, mijoz):
        with pytest.raises(NotogriMalumotXato):
            buyurtmalar.yaratish(mijoz.id, [])

    def test_kam_qoldiq_hodisasi(self, mahsulotlar, buyurtmalar, mijoz, hodisalar):
        mahsulotlar.yaratish("Noutbuk", 1000, 8)
        buyurtmalar.yaratish(mijoz.id, [(1, 4)])  # qoldiq 4 <= 5
        assert any(isinstance(h, QoldiqKamaydi) and h.qoldiq == 4 for h in hodisalar)

    def test_tolash(self, mahsulotlar, buyurtmalar, mijoz, hodisalar):
        mahsulotlar.yaratish("Noutbuk", 1000, 10)
        b = buyurtmalar.yaratish(mijoz.id, [(1, 1)])
        assert buyurtmalar.tolash(b.id, mijoz).holati == BuyurtmaHolati.TOLANGAN
        assert any(isinstance(h, BuyurtmaTolandi) for h in hodisalar)

    def test_bekor_qilish_mahsulotni_qaytaradi(self, mahsulotlar, buyurtmalar, mijoz, hodisalar):
        mahsulotlar.yaratish("Noutbuk", 1000, 10)
        b = buyurtmalar.yaratish(mijoz.id, [(1, 4)])
        assert mahsulotlar.olish(1).qoldiq == 6
        buyurtmalar.bekor_qilish(b.id, mijoz)
        assert mahsulotlar.olish(1).qoldiq == 10
        assert any(isinstance(h, BuyurtmaBekorQilindi) for h in hodisalar)

    def test_tolangan_buyurtmani_bekor_qilib_bolmaydi(self, mahsulotlar, buyurtmalar, mijoz):
        mahsulotlar.yaratish("Noutbuk", 1000, 10)
        b = buyurtmalar.yaratish(mijoz.id, [(1, 1)])
        buyurtmalar.tolash(b.id, mijoz)
        with pytest.raises(HolatXato):
            buyurtmalar.bekor_qilish(b.id, mijoz)
        assert mahsulotlar.olish(1).qoldiq == 9  # qoldiq qaytarilmagan

    def test_boshqa_mijoz_buyurtmasiga_kira_olmaydi(self, mahsulotlar, buyurtmalar, mijoz, auth):
        boshqa = auth.royxatdan_otkazish("mijoz2", "maxfiy123")
        mahsulotlar.yaratish("Noutbuk", 1000, 10)
        b = buyurtmalar.yaratish(mijoz.id, [(1, 1)])
        with pytest.raises(RuxsatXato):
            buyurtmalar.olish(b.id, boshqa)
        with pytest.raises(RuxsatXato):
            buyurtmalar.tolash(b.id, boshqa)

    def test_admin_hamma_buyurtmalarni_koradi(self, mahsulotlar, buyurtmalar, mijoz, admin):
        mahsulotlar.yaratish("Noutbuk", 1000, 10)
        b = buyurtmalar.yaratish(mijoz.id, [(1, 1)])
        assert buyurtmalar.olish(b.id, admin).id == b.id
        assert len(buyurtmalar.royxat(admin)) == 1

    def test_ishlatilgan_mahsulotni_ochirib_bolmaydi(self, mahsulotlar, buyurtmalar, mijoz):
        mahsulotlar.yaratish("Noutbuk", 1000, 10)
        buyurtmalar.yaratish(mijoz.id, [(1, 1)])
        with pytest.raises(HolatXato):
            mahsulotlar.ochirish(1)


class TestAuthService:
    def test_royxatdan_otish(self, auth):
        f = auth.royxatdan_otkazish("  Ali ", "maxfiy123")
        assert f.login == "ali"
        assert f.rol == Rol.MIJOZ
        assert f.parol_hash != "maxfiy123"

    def test_band_login(self, auth):
        auth.royxatdan_otkazish("ali", "maxfiy123")
        with pytest.raises(BandLoginXato):
            auth.royxatdan_otkazish("ALI", "boshqa123")

    @pytest.mark.parametrize("login, parol", [("al", "maxfiy123"), ("ali", "123")])
    def test_qisqa_login_yoki_parol(self, auth, login, parol):
        with pytest.raises(NotogriMalumotXato):
            auth.royxatdan_otkazish(login, parol)

    def test_kirish_va_token(self, auth):
        f = auth.royxatdan_otkazish("ali", "maxfiy123")
        token = auth.kirish("ali", "maxfiy123")
        assert auth.token_boyicha_foydalanuvchi(token).id == f.id

    def test_notogri_parol(self, auth):
        auth.royxatdan_otkazish("ali", "maxfiy123")
        with pytest.raises(AutentifikatsiyaXato):
            auth.kirish("ali", "xato-parol")

    def test_mavjud_bolmagan_foydalanuvchi(self, auth):
        with pytest.raises(AutentifikatsiyaXato):
            auth.kirish("yoq", "maxfiy123")

    def test_admin_ikki_marta_yaratilmaydi(self, auth):
        auth.admin_yaratish_agar_yoq("admin", "admin123")
        auth.admin_yaratish_agar_yoq("admin", "admin123")  # xato bermasligi kerak
