"""Tizim holatini kuzatish uchun endpointlar: salomatlik tekshiruvi va ko'rsatkichlar."""
import logging

from fastapi import APIRouter, Depends, Response
from fastapi.responses import JSONResponse

from app.api.dependencies import container_olish
from app.container import Container
from app.infrastructure import metrics

router = APIRouter(tags=["Tizim"])
log = logging.getLogger("dokon.tizim")


@router.get("/health", summary="Salomatlik tekshiruvi (healthcheck)")
def health(c: Container = Depends(container_olish)):
    try:
        c.mahsulot_xizmati.soni()  # bazaga murojaat qilib ko'ramiz
    except Exception:
        log.exception("Salomatlik tekshiruvi muvaffaqiyatsiz")
        return JSONResponse(status_code=503, content={"holat": "xato", "baza": "mavjud emas"})
    return {"holat": "ok", "baza": "ok", "versiya": c.sozlamalar.versiya}


@router.get("/metrics", summary="Prometheus ko'rsatkichlari", include_in_schema=True)
def ko_rsatkichlar():
    kontent, turi = metrics.matn_korinishida()
    return Response(content=kontent, media_type=turi)
