import jwt
import pytest

from app.domain.exceptions import AutentifikatsiyaXato
from app.infrastructure.security import JWTTokenXizmati, PBKDF2ParolHasher

KALIT = "k" * 40


class TestParolHasher:
    def test_xesh_parolning_ozi_emas(self):
        h = PBKDF2ParolHasher(1000)
        assert "maxfiy123" not in h.hash("maxfiy123")

    def test_bir_xil_parol_har_gal_boshqa_xesh_beradi(self):
        h = PBKDF2ParolHasher(1000)
        assert h.hash("maxfiy123") != h.hash("maxfiy123")  # tuz (salt) tufayli

    def test_tekshirish(self):
        h = PBKDF2ParolHasher(1000)
        xesh = h.hash("maxfiy123")
        assert h.tekshirish("maxfiy123", xesh)
        assert not h.tekshirish("boshqa", xesh)

    @pytest.mark.parametrize("buzuq", ["", "abc", "a$b$c$d", "pbkdf2_sha256$x$zz$yy"])
    def test_buzuq_xesh_xato_bermaydi(self, buzuq):
        assert PBKDF2ParolHasher(1000).tekshirish("parol", buzuq) is False


class TestToken:
    def test_yaratish_va_oqish(self):
        t = JWTTokenXizmati(KALIT)
        yuk = t.oqish(t.yaratish(7, "admin"))
        assert yuk["sub"] == "7"
        assert yuk["rol"] == "admin"

    def test_muddati_tugagan_token(self):
        t = JWTTokenXizmati(KALIT, muddat_daqiqa=-1)
        with pytest.raises(AutentifikatsiyaXato, match="muddati"):
            t.oqish(t.yaratish(1, "mijoz"))

    def test_boshqa_kalit_bilan_imzolangan_token(self):
        token = JWTTokenXizmati("b" * 40).yaratish(1, "mijoz")
        with pytest.raises(AutentifikatsiyaXato):
            JWTTokenXizmati(KALIT).oqish(token)

    def test_buzilgan_token(self):
        with pytest.raises(AutentifikatsiyaXato):
            JWTTokenXizmati(KALIT).oqish("bu.token.emas")

    def test_imzosiz_token_qabul_qilinmaydi(self):
        imzosiz = jwt.encode({"sub": "1"}, key=None, algorithm="none")
        with pytest.raises(AutentifikatsiyaXato):
            JWTTokenXizmati(KALIT).oqish(imzosiz)
