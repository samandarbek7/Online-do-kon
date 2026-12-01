from app.domain.events import BuyurtmaBekorQilindi, BuyurtmaYaratildi
from app.infrastructure.event_bus import InProcessHodisaShinasi


def test_obunachi_hodisani_oladi():
    shina = InProcessHodisaShinasi()
    olingan = []
    shina.obuna(BuyurtmaYaratildi, olingan.append)
    h = BuyurtmaYaratildi(1, 2, 3000)
    shina.chiqarish(h)
    assert olingan == [h]


def test_boshqa_turdagi_hodisa_yetib_bormaydi():
    shina = InProcessHodisaShinasi()
    olingan = []
    shina.obuna(BuyurtmaYaratildi, olingan.append)
    shina.chiqarish(BuyurtmaBekorQilindi(1))
    assert olingan == []


def test_bir_nechta_obunachi():
    shina = InProcessHodisaShinasi()
    a, b = [], []
    shina.obuna(BuyurtmaYaratildi, a.append)
    shina.obuna(BuyurtmaYaratildi, b.append)
    shina.chiqarish(BuyurtmaYaratildi(1, 1, 10))
    assert len(a) == len(b) == 1


def test_bitta_ishlovchi_xatosi_boshqalarni_toxtatmaydi():
    shina = InProcessHodisaShinasi()
    olingan = []

    def buzuq(_):
        raise RuntimeError("xato")

    shina.obuna(BuyurtmaYaratildi, buzuq)
    shina.obuna(BuyurtmaYaratildi, olingan.append)
    shina.chiqarish(BuyurtmaYaratildi(1, 1, 10))
    assert len(olingan) == 1


def test_obunachisiz_hodisa_xato_bermaydi():
    InProcessHodisaShinasi().chiqarish(BuyurtmaYaratildi(1, 1, 10))
