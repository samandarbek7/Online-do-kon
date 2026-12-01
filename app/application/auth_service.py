"""Autentifikatsiya (kim ekanini aniqlash) va foydalanuvchilarni ro'yxatdan o'tkazish."""
from app.domain.exceptions import AutentifikatsiyaXato, BandLoginXato, NotogriMalumotXato
from app.domain.models import Foydalanuvchi, Rol
from app.domain.ports import ParolHasher, TokenXizmati, UnitOfWorkFactory

MIN_LOGIN = 3
MIN_PAROL = 6


class AuthService:
    def __init__(self, uow_factory: UnitOfWorkFactory, hasher: ParolHasher, tokenlar: TokenXizmati):
        self._uow_factory = uow_factory
        self._hasher = hasher
        self._tokenlar = tokenlar

    def royxatdan_otkazish(self, login: str, parol: str, rol: Rol = Rol.MIJOZ) -> Foydalanuvchi:
        login = login.strip().lower()
        if len(login) < MIN_LOGIN:
            raise NotogriMalumotXato(f"Login kamida {MIN_LOGIN} ta belgidan iborat bo'lishi kerak")
        if len(parol) < MIN_PAROL:
            raise NotogriMalumotXato(f"Parol kamida {MIN_PAROL} ta belgidan iborat bo'lishi kerak")
        with self._uow_factory() as uow:
            if uow.foydalanuvchilar.login_boyicha(login) is not None:
                raise BandLoginXato("Bu login band")
            foydalanuvchi = Foydalanuvchi(None, login, self._hasher.hash(parol), rol)
            foydalanuvchi = uow.foydalanuvchilar.qoshish(foydalanuvchi)
            uow.commit()
        return foydalanuvchi

    def admin_yaratish_agar_yoq(self, login: str, parol: str) -> None:
        with self._uow_factory() as uow:
            mavjud = uow.foydalanuvchilar.login_boyicha(login.strip().lower())
        if mavjud is None:
            self.royxatdan_otkazish(login, parol, Rol.ADMIN)

    def kirish(self, login: str, parol: str) -> str:
        with self._uow_factory() as uow:
            foydalanuvchi = uow.foydalanuvchilar.login_boyicha(login.strip().lower())
        if foydalanuvchi is None or not self._hasher.tekshirish(parol, foydalanuvchi.parol_hash):
            raise AutentifikatsiyaXato("Login yoki parol noto'g'ri")
        return self._tokenlar.yaratish(foydalanuvchi.id, foydalanuvchi.rol.value)

    def token_boyicha_foydalanuvchi(self, token: str) -> Foydalanuvchi:
        malumot = self._tokenlar.oqish(token)
        try:
            foydalanuvchi_id = int(malumot["sub"])
        except (KeyError, ValueError):
            raise AutentifikatsiyaXato("Token noto'g'ri tuzilgan") from None
        with self._uow_factory() as uow:
            foydalanuvchi = uow.foydalanuvchilar.id_boyicha(foydalanuvchi_id)
        if foydalanuvchi is None:
            raise AutentifikatsiyaXato("Foydalanuvchi topilmadi")
        return foydalanuvchi
