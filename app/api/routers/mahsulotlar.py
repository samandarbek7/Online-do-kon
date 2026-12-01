from fastapi import APIRouter, Depends, Query, Response

from app.api.dependencies import admin_talab, mahsulot_xizmati
from app.api.schemas import MahsulotChiqish, MahsulotYangilash, MahsulotYaratish, XatoJavob
from app.application.mahsulot_service import MahsulotService

router = APIRouter(prefix="/mahsulotlar", tags=["Mahsulotlar"])


@router.get("", response_model=list[MahsulotChiqish], summary="Mahsulotlar ro'yxati")
def royxat(
    skip: int = Query(0, ge=0, description="Nechta yozuvni o'tkazib yuborish"),
    limit: int = Query(20, ge=1, le=100, description="Eng ko'pi bilan nechta yozuv"),
    xizmat: MahsulotService = Depends(mahsulot_xizmati),
):
    return xizmat.royxat(skip, limit)


@router.get(
    "/{mahsulot_id}",
    response_model=MahsulotChiqish,
    summary="Mahsulotni id bo'yicha olish",
    responses={404: {"model": XatoJavob, "description": "Mahsulot topilmadi"}},
)
def olish(mahsulot_id: int, xizmat: MahsulotService = Depends(mahsulot_xizmati)):
    return xizmat.olish(mahsulot_id)


@router.post(
    "",
    response_model=MahsulotChiqish,
    status_code=201,
    summary="Yangi mahsulot qo'shish (admin)",
    dependencies=[Depends(admin_talab)],
    responses={401: {"model": XatoJavob}, 403: {"model": XatoJavob}},
)
def yaratish(
    malumot: MahsulotYaratish,
    javob: Response,
    xizmat: MahsulotService = Depends(mahsulot_xizmati),
):
    mahsulot = xizmat.yaratish(malumot.nomi, malumot.narx, malumot.qoldiq)
    javob.headers["Location"] = f"/mahsulotlar/{mahsulot.id}"
    return mahsulot


@router.patch(
    "/{mahsulot_id}",
    response_model=MahsulotChiqish,
    summary="Mahsulotni qisman yangilash (admin)",
    dependencies=[Depends(admin_talab)],
    responses={404: {"model": XatoJavob}, 401: {"model": XatoJavob}, 403: {"model": XatoJavob}},
)
def yangilash(
    mahsulot_id: int,
    malumot: MahsulotYangilash,
    xizmat: MahsulotService = Depends(mahsulot_xizmati),
):
    return xizmat.yangilash(mahsulot_id, malumot.nomi, malumot.narx, malumot.qoldiq)


@router.delete(
    "/{mahsulot_id}",
    status_code=204,
    summary="Mahsulotni o'chirish (admin)",
    dependencies=[Depends(admin_talab)],
    responses={
        404: {"model": XatoJavob},
        409: {"model": XatoJavob, "description": "Mahsulot buyurtmalarda ishlatilgan"},
    },
)
def ochirish(mahsulot_id: int, xizmat: MahsulotService = Depends(mahsulot_xizmati)):
    xizmat.ochirish(mahsulot_id)
