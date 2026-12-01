"""Bog'liqliklarni kiritish (Dependency Injection): FastAPI Depends orqali."""
from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.application.auth_service import AuthService
from app.application.buyurtma_service import BuyurtmaService
from app.application.mahsulot_service import MahsulotService
from app.container import Container
from app.domain.exceptions import AutentifikatsiyaXato, RuxsatXato
from app.domain.models import Foydalanuvchi, Rol

bearer = HTTPBearer(auto_error=False, description="Kirish (login) orqali olingan JWT token")


def container_olish(request: Request) -> Container:
    return request.app.state.container


def mahsulot_xizmati(c: Container = Depends(container_olish)) -> MahsulotService:
    return c.mahsulot_xizmati


def buyurtma_xizmati(c: Container = Depends(container_olish)) -> BuyurtmaService:
    return c.buyurtma_xizmati


def auth_xizmati(c: Container = Depends(container_olish)) -> AuthService:
    return c.auth_xizmati


def joriy_foydalanuvchi(
    malumot: HTTPAuthorizationCredentials | None = Depends(bearer),
    auth: AuthService = Depends(auth_xizmati),
) -> Foydalanuvchi:
    if malumot is None:
        raise AutentifikatsiyaXato("Avtorizatsiya talab qilinadi (Bearer token)")
    return auth.token_boyicha_foydalanuvchi(malumot.credentials)


def admin_talab(foydalanuvchi: Foydalanuvchi = Depends(joriy_foydalanuvchi)) -> Foydalanuvchi:
    if foydalanuvchi.rol != Rol.ADMIN:
        raise RuxsatXato("Bu amal faqat administratorlar uchun")
    return foydalanuvchi
