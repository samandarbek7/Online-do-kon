"""Ilovaning kirish nuqtasi: FastAPI ilovasini yig'adi."""
import logging
import time
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse

from app.api.routers import auth, buyurtmalar, mahsulotlar, tizim
from app.config import Settings
from app.container import Container
from app.domain import exceptions as xatolar
from app.infrastructure import metrics, migratsiyalar
from app.infrastructure.logging_config import request_id_var, setup_logging
from app.seed import boshlangich_malumotlar

log = logging.getLogger("dokon")

STATIK_PAPKA = Path(__file__).resolve().parent / "static"

TAVSIF = """
**Online do'kon** — mahsulotlar va buyurtmalarni boshqarish uchun REST API.

* Mahsulotlar ro'yxatini hamma ko'ra oladi.
* Buyurtma berish uchun ro'yxatdan o'tib, `/auth/kirish` orqali token olish kerak.
* Mahsulot qo'shish, o'zgartirish va o'chirish faqat administratorga ruxsat etiladi.

Himoyalangan endpointlarni sinash uchun sahifa tepasidagi **Authorize** tugmasiga tokenni kiriting.
"""

TEGLAR = [
    {"name": "Autentifikatsiya", "description": "Ro'yxatdan o'tish va tizimga kirish"},
    {"name": "Mahsulotlar", "description": "Mahsulotlar katalogi"},
    {"name": "Buyurtmalar", "description": "Buyurtma berish, to'lash va bekor qilish"},
    {"name": "Tizim", "description": "Salomatlik tekshiruvi va ko'rsatkichlar"},
]

# Domen xatosi turiga mos HTTP status kodlari (domen HTTP haqida bilmaydi, moslik shu yerda)
HTTP_KODLAR: list[tuple[type, int]] = [
    (xatolar.TopilmadiXato, 404),
    (xatolar.NotogriMalumotXato, 422),
    (xatolar.QoldiqYetarliEmasXato, 409),
    (xatolar.HolatXato, 409),
    (xatolar.BandLoginXato, 409),
    (xatolar.AutentifikatsiyaXato, 401),
    (xatolar.RuxsatXato, 403),
]


def create_app(sozlamalar: Settings | None = None) -> FastAPI:
    sozlamalar = sozlamalar or Settings.muhitdan()
    setup_logging(sozlamalar.log_daraja, sozlamalar.log_format)
    container = Container(sozlamalar)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        if container.engine is not None and sozlamalar.avto_migratsiya:
            migratsiyalar.yangilash(sozlamalar.database_url)
        boshlangich_malumotlar(container)
        log.info("Ilova ishga tushdi", extra={"versiya": sozlamalar.versiya, "storage": sozlamalar.storage})
        yield
        container.yopish()
        log.info("Ilova to'xtatildi")

    app = FastAPI(
        title=sozlamalar.app_nomi,
        version=sozlamalar.versiya,
        description=TAVSIF,
        openapi_tags=TEGLAR,
        lifespan=lifespan,
    )
    app.state.container = container

    for router in (tizim.router, auth.router, mahsulotlar.router, buyurtmalar.router):
        app.include_router(router)

    @app.get("/", tags=["Tizim"], summary="Bosh sahifa")
    def bosh_sahifa():
        return {"xabar": "Online do'kon API ishlayapti", "dokon": "/dokon", "hujjatlar": "/docs"}

    @app.get("/dokon", response_class=HTMLResponse, include_in_schema=False)
    def dokon_sahifasi():
        """Do'konning veb-sahifasi: mahsulotlar, savat, buyurtmalar. API'dan foydalanadi."""
        return HTMLResponse((STATIK_PAPKA / "index.html").read_text(encoding="utf-8"))

    @app.exception_handler(xatolar.DomainXato)
    async def domain_xatosi(request: Request, xato: xatolar.DomainXato):
        kod = next((k for tur, k in HTTP_KODLAR if isinstance(xato, tur)), 400)
        sarlavhalar = {"WWW-Authenticate": "Bearer"} if kod == 401 else None
        return JSONResponse(status_code=kod, content={"detail": xato.xabar}, headers=sarlavhalar)

    @app.middleware("http")
    async def kuzatuv(request: Request, call_next):
        so_rov_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:12]
        request_id_var.set(so_rov_id)
        boshlandi = time.perf_counter()
        try:
            javob = await call_next(request)
        except Exception:
            log.exception("Kutilmagan xato", extra={"metod": request.method, "yol": request.url.path})
            metrics.HTTP_SOROVLAR.labels(request.method, "xato", "500").inc()
            raise
        davomiylik = time.perf_counter() - boshlandi
        marshrut = request.scope.get("route")
        yol = marshrut.path if marshrut else "tanilmagan"
        metrics.HTTP_SOROVLAR.labels(request.method, yol, str(javob.status_code)).inc()
        metrics.HTTP_DAVOMIYLIK.labels(request.method, yol).observe(davomiylik)
        daraja = logging.DEBUG if yol in {"/health", "/metrics"} else logging.INFO
        log.log(
            daraja,
            "HTTP so'rov",
            extra={
                "metod": request.method,
                "yol": request.url.path,
                "status": javob.status_code,
                "davomiylik_ms": round(davomiylik * 1000, 2),
            },
        )
        javob.headers["X-Request-ID"] = so_rov_id
        return javob

    return app


app = create_app()
