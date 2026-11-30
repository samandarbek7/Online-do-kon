from fastapi import FastAPI, HTTPException
app = FastAPI(title="Online do'kon")


@app.get("/")
def bosh_sahifa():
    return {"xabar": "Online do'kon API ishlayapti"}


mahsulotlar = [
    {"id": 1, "nomi": "Noutbuk", "narx": 7500000},
    {"id": 2, "nomi": "Sichqoncha", "narx": 150000},
]


@app.get("/mahsulotlar")
def mahsulotlar_royxati():
    return mahsulotlar


@app.get("/mahsulotlar/{mahsulot_id}")
def mahsulot_olish(mahsulot_id: int):
    for m in mahsulotlar:
        if m["id"] == mahsulot_id:
            return m
    raise HTTPException(status_code=404, detail="Mahsulot topilmadi")