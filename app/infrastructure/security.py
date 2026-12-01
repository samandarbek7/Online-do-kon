"""Parolni xeshlash va JWT tokenlar bilan ishlash."""
import hashlib
import hmac
import os
from datetime import datetime, timedelta, timezone

import jwt

from app.domain.exceptions import AutentifikatsiyaXato
from app.domain.ports import ParolHasher, TokenXizmati


class PBKDF2ParolHasher(ParolHasher):
    """Parolni PBKDF2-HMAC-SHA256 bilan, har bir parol uchun alohida tuz (salt) bilan xeshlaydi."""

    def __init__(self, iteratsiya: int = 200_000):
        self._iteratsiya = iteratsiya

    def hash(self, parol: str) -> str:
        tuz = os.urandom(16)
        xesh = hashlib.pbkdf2_hmac("sha256", parol.encode(), tuz, self._iteratsiya)
        return f"pbkdf2_sha256${self._iteratsiya}${tuz.hex()}${xesh.hex()}"

    def tekshirish(self, parol: str, hash_qiymat: str) -> bool:
        try:
            _, iteratsiya, tuz_hex, xesh_hex = hash_qiymat.split("$")
            xesh = hashlib.pbkdf2_hmac(
                "sha256", parol.encode(), bytes.fromhex(tuz_hex), int(iteratsiya)
            )
        except (ValueError, TypeError):
            return False
        return hmac.compare_digest(xesh.hex(), xesh_hex)


class JWTTokenXizmati(TokenXizmati):
    ALGORITM = "HS256"

    def __init__(self, maxfiy_kalit: str, muddat_daqiqa: int = 60):
        self._kalit = maxfiy_kalit
        self._muddat = timedelta(minutes=muddat_daqiqa)

    def yaratish(self, foydalanuvchi_id: int, rol: str) -> str:
        hozir = datetime.now(timezone.utc)
        yuk = {
            "sub": str(foydalanuvchi_id),
            "rol": rol,
            "iat": hozir,
            "exp": hozir + self._muddat,
        }
        return jwt.encode(yuk, self._kalit, algorithm=self.ALGORITM)

    def oqish(self, token: str) -> dict:
        try:
            return jwt.decode(token, self._kalit, algorithms=[self.ALGORITM])
        except jwt.ExpiredSignatureError:
            raise AutentifikatsiyaXato("Token muddati tugagan") from None
        except jwt.InvalidTokenError:
            raise AutentifikatsiyaXato("Yaroqsiz token") from None
