# Online do'kon API hujjati

Interaktiv hujjat server ishga tushgach `http://127.0.0.1:8000/docs` (Swagger) va `/redoc` manzillarida ochiladi.
To'liq OpenAPI tavsifi: [`openapi.json`](openapi.json).

## Umumiy qoidalar

| Mavzu | Qoida |
|---|---|
| Format | So'rov va javoblar JSON |
| Autentifikatsiya | `Authorization: Bearer <token>` sarlavhasi (token `/auth/kirish` dan olinadi) |
| Rollar | `mijoz` (standart) va `admin` |
| Sahifalash | `?skip=0&limit=20` (`limit` 1 dan 100 gacha) |
| Kuzatuv | Har bir javobda `X-Request-ID` sarlavhasi bor; so'rovda yuborilsa, o'sha qaytariladi |
| Xato formati | `{"detail": "xato matni"}` |

## Status kodlari

| Kod | Qachon |
|---|---|
| 200 | Muvaffaqiyatli o'qish yoki yangilash |
| 201 | Yangi resurs yaratildi (`Location` sarlavhasi bilan) |
| 204 | O'chirildi, javob tanasi yo'q |
| 401 | Token yo'q, noto'g'ri yoki muddati tugagan; login/parol xato |
| 403 | Huquq yo'q (mijoz admin amalini yoki boshqa mijoz buyurtmasini so'radi) |
| 404 | Resurs topilmadi |
| 409 | Ziddiyat: login band, qoldiq yetarli emas, buyurtma holati mos emas |
| 422 | Kiritilgan ma'lumot qoidalarga zid |
| 503 | Ma'lumotlar bazasi mavjud emas (`/health`) |

## Endpointlar

### Autentifikatsiya

| Metod | Yo'l | Kim | Tavsif |
|---|---|---|---|
| POST | `/auth/royxatdan-otish` | hamma | Yangi mijoz yaratadi (201) |
| POST | `/auth/kirish` | hamma | Login va parol bo'yicha JWT token beradi |
| GET | `/auth/men` | tizimga kirgan | Joriy foydalanuvchi ma'lumotlari |

### Mahsulotlar

| Metod | Yo'l | Kim | Tavsif |
|---|---|---|---|
| GET | `/mahsulotlar` | hamma | Ro'yxat (sahifalash bilan) |
| GET | `/mahsulotlar/{id}` | hamma | Bitta mahsulot (404, agar yo'q bo'lsa) |
| POST | `/mahsulotlar` | admin | Yangi mahsulot (201) |
| PATCH | `/mahsulotlar/{id}` | admin | Qisman yangilash |
| DELETE | `/mahsulotlar/{id}` | admin | O'chirish (204); buyurtmada ishlatilgan bo'lsa 409 |

### Buyurtmalar

| Metod | Yo'l | Kim | Tavsif |
|---|---|---|---|
| POST | `/buyurtmalar` | tizimga kirgan | Buyurtma berish; ombor qoldig'i avtomatik kamayadi |
| GET | `/buyurtmalar` | tizimga kirgan | Mijoz o'zinikini, admin hammasini ko'radi |
| GET | `/buyurtmalar/{id}` | egasi yoki admin | Bitta buyurtma |
| POST | `/buyurtmalar/{id}/tolash` | egasi yoki admin | `yangi` -> `tolangan` |
| POST | `/buyurtmalar/{id}/bekor-qilish` | egasi yoki admin | `yangi` -> `bekor_qilingan`, qoldiq omborga qaytadi |

### Tizim

| Metod | Yo'l | Tavsif |
|---|---|---|
| GET | `/` | Bosh sahifa (JSON) |
| GET | `/dokon` | Do'konning veb-sahifasi (HTML). U yuqoridagi API'dan foydalanadi |
| GET | `/health` | Salomatlik tekshiruvi (bazaga murojaat bilan) |
| GET | `/metrics` | Prometheus formatidagi ko'rsatkichlar |

## Buyurtma holatlari

```
yangi ──tolash──> tolangan
  │
  └─bekor-qilish─> bekor_qilingan
```

`tolangan` va `bekor_qilingan` holatlaridan boshqa holatga o'tib bo'lmaydi (409).

## Namunaviy so'rovlar

Ro'yxatdan o'tish va kirish:

```bash
curl -X POST http://127.0.0.1:8000/auth/royxatdan-otish \
  -H "Content-Type: application/json" \
  -d '{"login": "ali", "parol": "maxfiy123"}'
# 201 {"id": 2, "login": "ali", "rol": "mijoz"}

curl -X POST http://127.0.0.1:8000/auth/kirish \
  -H "Content-Type: application/json" \
  -d '{"login": "ali", "parol": "maxfiy123"}'
# 200 {"access_token": "eyJhbGciOi...", "token_turi": "bearer"}
```

Buyurtma berish:

```bash
curl -X POST http://127.0.0.1:8000/buyurtmalar \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"qatorlar": [{"mahsulot_id": 1, "miqdor": 2}]}'
# 201 {"id": 1, "foydalanuvchi_id": 2, "holati": "yangi", "jami_summa": 15000000, ...}
```

Qoldiq yetmasa:

```bash
# 409 {"detail": "'Noutbuk' uchun qoldiq yetarli emas (mavjud: 8, kerak: 99)"}
```

Mahsulotlarni sahifalash:

```bash
curl "http://127.0.0.1:8000/mahsulotlar?skip=0&limit=2"
```
