"""API uchun ma'lumot shakllari (DTO). So'rov va javob formati shu yerda tavsiflanadi."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.domain.models import BuyurtmaHolati, Rol


class MahsulotYaratish(BaseModel):
    nomi: str = Field(min_length=1, max_length=200, examples=["Noutbuk"])
    narx: int = Field(gt=0, description="Narx so'mda", examples=[7500000])
    qoldiq: int = Field(default=0, ge=0, description="Ombordagi miqdor", examples=[10])


class MahsulotYangilash(BaseModel):
    nomi: str | None = Field(default=None, min_length=1, max_length=200)
    narx: int | None = Field(default=None, gt=0)
    qoldiq: int | None = Field(default=None, ge=0)


class MahsulotChiqish(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nomi: str
    narx: int
    qoldiq: int


class RoyxatdanOtish(BaseModel):
    login: str = Field(min_length=3, max_length=50, examples=["mijoz1"])
    parol: str = Field(min_length=6, max_length=128, examples=["maxfiy123"])


class Kirish(BaseModel):
    login: str = Field(examples=["admin"])
    parol: str = Field(examples=["admin123"])


class TokenJavob(BaseModel):
    access_token: str
    token_turi: str = "bearer"


class FoydalanuvchiChiqish(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    login: str
    rol: Rol


class BuyurtmaQatoriKirish(BaseModel):
    mahsulot_id: int = Field(gt=0, examples=[1])
    miqdor: int = Field(gt=0, examples=[2])


class BuyurtmaYaratish(BaseModel):
    qatorlar: list[BuyurtmaQatoriKirish] = Field(min_length=1)


class BuyurtmaQatoriChiqish(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    mahsulot_id: int
    miqdor: int
    narx: int
    summa: int


class BuyurtmaChiqish(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    foydalanuvchi_id: int
    holati: BuyurtmaHolati
    jami_summa: int
    yaratilgan: datetime
    qatorlar: list[BuyurtmaQatoriChiqish]


class XatoJavob(BaseModel):
    detail: str
