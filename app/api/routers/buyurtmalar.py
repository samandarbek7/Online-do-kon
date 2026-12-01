from fastapi import APIRouter, Depends, Query, Response

from app.api.dependencies import buyurtma_xizmati, joriy_foydalanuvchi
from app.api.schemas import BuyurtmaChiqish, BuyurtmaYaratish, XatoJavob
from app.application.buyurtma_service import BuyurtmaService
from app.domain.models import Foydalanuvchi

router = APIRouter(
    prefix="/buyurtmalar",
    tags=["Buyurtmalar"],
    responses={401: {"model": XatoJavob, "description": "Avtorizatsiya talab qilinadi"}},
)


@router.post(
    "",
    response_model=BuyurtmaChiqish,
    status_code=201,
    summary="Yangi buyurtma berish",
    responses={
        404: {"model": XatoJavob, "description": "Mahsulot topilmadi"},
        409: {"model": XatoJavob, "description": "Ombordagi qoldiq yetarli emas"},
    },
)
def yaratish(
    malumot: BuyurtmaYaratish,
    javob: Response,
    foydalanuvchi: Foydalanuvchi = Depends(joriy_foydalanuvchi),
    xizmat: BuyurtmaService = Depends(buyurtma_xizmati),
):
    qatorlar = [(q.mahsulot_id, q.miqdor) for q in malumot.qatorlar]
    buyurtma = xizmat.yaratish(foydalanuvchi.id, qatorlar)
    javob.headers["Location"] = f"/buyurtmalar/{buyurtma.id}"
    return buyurtma


@router.get("", response_model=list[BuyurtmaChiqish], summary="Buyurtmalar ro'yxati")
def royxat(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    foydalanuvchi: Foydalanuvchi = Depends(joriy_foydalanuvchi),
    xizmat: BuyurtmaService = Depends(buyurtma_xizmati),
):
    """Mijoz faqat o'z buyurtmalarini, administrator hammasini ko'radi."""
    return xizmat.royxat(foydalanuvchi, skip, limit)


@router.get(
    "/{buyurtma_id}",
    response_model=BuyurtmaChiqish,
    summary="Buyurtmani id bo'yicha olish",
    responses={404: {"model": XatoJavob}, 403: {"model": XatoJavob}},
)
def olish(
    buyurtma_id: int,
    foydalanuvchi: Foydalanuvchi = Depends(joriy_foydalanuvchi),
    xizmat: BuyurtmaService = Depends(buyurtma_xizmati),
):
    return xizmat.olish(buyurtma_id, foydalanuvchi)


@router.post(
    "/{buyurtma_id}/tolash",
    response_model=BuyurtmaChiqish,
    summary="Buyurtmani to'lash",
    responses={404: {"model": XatoJavob}, 403: {"model": XatoJavob}, 409: {"model": XatoJavob}},
)
def tolash(
    buyurtma_id: int,
    foydalanuvchi: Foydalanuvchi = Depends(joriy_foydalanuvchi),
    xizmat: BuyurtmaService = Depends(buyurtma_xizmati),
):
    return xizmat.tolash(buyurtma_id, foydalanuvchi)


@router.post(
    "/{buyurtma_id}/bekor-qilish",
    response_model=BuyurtmaChiqish,
    summary="Buyurtmani bekor qilish",
    responses={404: {"model": XatoJavob}, 403: {"model": XatoJavob}, 409: {"model": XatoJavob}},
)
def bekor_qilish(
    buyurtma_id: int,
    foydalanuvchi: Foydalanuvchi = Depends(joriy_foydalanuvchi),
    xizmat: BuyurtmaService = Depends(buyurtma_xizmati),
):
    return xizmat.bekor_qilish(buyurtma_id, foydalanuvchi)
