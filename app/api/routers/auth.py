from fastapi import APIRouter, Depends

from app.api.dependencies import auth_xizmati, joriy_foydalanuvchi
from app.api.schemas import (
    FoydalanuvchiChiqish,
    Kirish,
    RoyxatdanOtish,
    TokenJavob,
    XatoJavob,
)
from app.application.auth_service import AuthService
from app.domain.models import Foydalanuvchi

router = APIRouter(prefix="/auth", tags=["Autentifikatsiya"])


@router.post(
    "/royxatdan-otish",
    response_model=FoydalanuvchiChiqish,
    status_code=201,
    summary="Yangi mijoz sifatida ro'yxatdan o'tish",
    responses={409: {"model": XatoJavob, "description": "Bu login band"}},
)
def royxatdan_otish(malumot: RoyxatdanOtish, xizmat: AuthService = Depends(auth_xizmati)):
    return xizmat.royxatdan_otkazish(malumot.login, malumot.parol)


@router.post(
    "/kirish",
    response_model=TokenJavob,
    summary="Tizimga kirish va JWT token olish",
    responses={401: {"model": XatoJavob, "description": "Login yoki parol noto'g'ri"}},
)
def kirish(malumot: Kirish, xizmat: AuthService = Depends(auth_xizmati)):
    return TokenJavob(access_token=xizmat.kirish(malumot.login, malumot.parol))


@router.get(
    "/men",
    response_model=FoydalanuvchiChiqish,
    summary="Joriy foydalanuvchi ma'lumotlari",
    responses={401: {"model": XatoJavob}},
)
def men(foydalanuvchi: Foydalanuvchi = Depends(joriy_foydalanuvchi)):
    return foydalanuvchi
