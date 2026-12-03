# Online do'kon

Mahsulotlar va buyurtmalarni boshqarish uchun REST API. Python va FastAPI asosida, toza (qatlamli) arxitekturada yozilgan.
Laboratoriya mashg'ulotlari L1–L15 uchun yagona loyiha sifatida ishlab chiqilgan.

## Imkoniyatlar

- Do'konning veb-sahifasi (`/dokon`): mahsulotlar, savat, buyurtmalar, kirish va ro'yxatdan o'tish
- Mahsulotlar katalogi (ro'yxat, id bo'yicha olish, qo'shish, o'zgartirish, o'chirish)
- Buyurtma berish, to'lash va bekor qilish; ombor qoldig'i tranzaksiya bilan boshqariladi
- JWT asosidagi autentifikatsiya va rollar (`mijoz`, `admin`)
- Hodisalarga asoslangan modul (buyurtma holati o'zgarganda xabar, statistika, ko'rsatkichlar)
- SQLite/SQL ma'lumotlar bazasi, Alembic migratsiyalari
- Jurnal yuritish (JSON loglar) va Prometheus ko'rsatkichlari
- Docker va CI (GitHub Actions)

## Loyiha tuzilmasi

```
Online do'kon/
├── app/
│   ├── main.py                    # ilovani yig'ish, xatolarni qayta ishlash, kuzatuv middleware'i
│   ├── container.py               # kompozitsiya ildizi: bog'liqliklar shu yerda ulanadi
│   ├── config.py                  # sozlamalar (muhit o'zgaruvchilaridan)
│   ├── seed.py                    # boshlang'ich ma'lumotlar (admin, namunaviy mahsulotlar)
│   ├── static/index.html          # do'konning veb-sahifasi (API'dan foydalanadi)
│   ├── domain/                    # biznes yadro (hech narsaga bog'liq emas)
│   │   ├── models.py              #   Mahsulot, Buyurtma, Foydalanuvchi va biznes qoidalari
│   │   ├── events.py              #   domen hodisalari
│   │   ├── exceptions.py          #   biznes xatolari
│   │   └── ports.py               #   interfeyslar: repozitoriya, UnitOfWork, token, hodisalar shinasi
│   ├── application/               # use-case'lar (xizmatlar)
│   │   ├── mahsulot_service.py
│   │   ├── buyurtma_service.py
│   │   ├── auth_service.py
│   │   └── event_handlers.py
│   ├── infrastructure/            # tashqi dunyo bilan ishlash (portlarning amalga oshirilishi)
│   │   ├── orm_models.py, database.py, repositories.py   # SQL
│   │   ├── memory_repositories.py                         # xotira (sinov uchun)
│   │   ├── security.py            #   parol xeshlash, JWT
│   │   ├── event_bus.py           #   hodisalar shinasi
│   │   └── logging_config.py, metrics.py, migratsiyalar.py
│   └── api/                       # HTTP qatlami
│       ├── schemas.py, dependencies.py
│       └── routers/               #   auth, mahsulotlar, buyurtmalar, tizim
├── migrations/                    # Alembic migratsiyalari (0001, 0002, 0003)
├── tests/                         # unit/, integration/, test_e2e.py
├── docs/                          # API.md, openapi.json
├── scripts/demo.py                # tizimni namoyish qilish
├── prometheus/prometheus.yml      # monitoring sozlamasi
├── .github/workflows/ci.yml       # uzluksiz integratsiya
├── Dockerfile, docker-compose.yml
├── requirements.txt, requirements-dev.txt
└── README.md
```

**Bog'liqlik qoidasi:** `api` → `application` → `domain` ← `infrastructure`.
Domen qatlami boshqa qatlamlarni, FastAPI'ni va SQLAlchemy'ni bilmaydi. Ma'lumotlar bazasini, token turini yoki
hodisalar shinasini almashtirish uchun faqat `infrastructure/` va `container.py` o'zgartiriladi.

## Ishga tushirish (Windows, PowerShell)

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
python -m uvicorn app.main:app
```

Brauzerda quyidagi manzillar ochiladi:

- `http://127.0.0.1:8000/dokon` — do'kon sahifasi (mahsulotlar, savat, buyurtma)
- `http://127.0.0.1:8000/docs` — API hujjati (Swagger)

Birinchi ishga tushirishda baza avtomatik yaratiladi (migratsiyalar
bajariladi), administrator va 3 ta namunaviy mahsulot qo'shiladi.

Standart administrator: login `admin`, parol `admin123` (haqiqiy muhitda `ADMIN_PAROL` va `SECRET_KEY` ni o'zgartiring).

> Windows'da dastur himoyasi `.exe` fayllarni bloklashi mumkin, shuning uchun buyruqlar `python -m ...` ko'rinishida yozilgan.

## Testlar

```
python -m pytest
python -m pytest --cov=app --cov-report=term-missing
```

## Namoyish

```
python -m scripts.demo
```

Server ishga tushirmasdan butun senariyni (ro'yxatdan o'tish, buyurtma, to'lov, xatolar, statistika) bosqichma-bosqich bajaradi.

## Migratsiyalar

```
python -m alembic upgrade head        # eng so'nggi holatga
python -m alembic downgrade -1        # bitta qadam orqaga
python -m alembic current             # joriy versiya
```

## Docker

```
docker compose up --build
```

API `http://localhost:8000`, Prometheus `http://localhost:9090` manzilida ishlaydi.

## Sozlamalar (muhit o'zgaruvchilari)

| O'zgaruvchi | Standart qiymat | Ma'nosi |
|---|---|---|
| `STORAGE` | `sql` | `sql` yoki `memory` |
| `DATABASE_URL` | `sqlite:///./dokon.db` | Ma'lumotlar bazasi manzili |
| `SECRET_KEY` | (ishlab chiqish kaliti) | JWT imzolash kaliti, ishlab chiqarishda albatta almashtiring |
| `TOKEN_MUDDATI_DAQIQA` | `60` | Token amal qilish muddati |
| `LOG_DARAJA` | `INFO` | Jurnal darajasi |
| `LOG_FORMAT` | `json` | `json` yoki `matn` |
| `AVTO_MIGRATSIYA` | `true` | Ishga tushganda migratsiyalarni bajarish |
| `ADMIN_LOGIN`, `ADMIN_PAROL` | `admin`, `admin123` | Boshlang'ich administrator |
| `DEMO_MAHSULOTLAR` | `true` | Bo'sh bazaga namunaviy mahsulotlar qo'shish |

## Laboratoriyalar xaritasi

| Lab | Mavzu | Loyihadagi o'rni |
|---|---|---|
| L1 | Versiyalarni boshqarish | Git, GitHub, branch, pull request |
| L2 | Boshlang'ich dasturiy tuzilma | `app/` paketi, qatlamlarga ajratish |
| L3 | Toza va oltiyoqlama arxitektura | `domain/`, `application/`, `infrastructure/`, `api/`, `ports.py` |
| L4 | Predmet sohasi obyektlari va xizmatlari | `domain/models.py`, `application/*_service.py` |
| L5 | Bog'liqliklarni boshqarish, andozalar | `container.py`, `api/dependencies.py` (DI, Repository, Unit of Work, Observer) |
| L6 | REST API | `api/routers/`, `api/schemas.py` |
| L7 | Interfeyslar tavsifi va texnik hujjatlar | OpenAPI, `docs/` |
| L8 | Ma'lumotlar bazasi, migratsiya, tranzaksiya | `infrastructure/orm_models.py`, `repositories.py`, `migrations/` |
| L9 | Hodisaga asoslangan modul | `domain/events.py`, `infrastructure/event_bus.py`, `application/event_handlers.py` |
| L10 | Konteynerlashtirish | `Dockerfile`, `docker-compose.yml` |
| L11 | Birlik va integratsion sinovlar | `tests/unit/`, `tests/integration/` |
| L12 | Uzluksiz integratsiya (CI) | `.github/workflows/ci.yml` |
| L13 | Autentifikatsiya va vakolatlar | `application/auth_service.py`, `infrastructure/security.py` |
| L14 | Jurnal, ko'rsatkichlar, monitoring | `infrastructure/logging_config.py`, `metrics.py`, `prometheus/` |
| L15 | Kompleks integratsiya va namoyish | `tests/test_e2e.py`, `scripts/demo.py` |
