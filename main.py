from fastapi import FastAPI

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