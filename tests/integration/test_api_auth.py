from tests.conftest import sarlavha


def test_royxatdan_otish(client):
    javob = client.post("/auth/royxatdan-otish", json={"login": "Ali", "parol": "maxfiy123"})
    assert javob.status_code == 201
    assert javob.json()["login"] == "ali"
    assert javob.json()["rol"] == "mijoz"
    assert "parol" not in javob.text  # parol yoki xeshi javobda bo'lmasligi kerak


def test_band_login_409(client):
    client.post("/auth/royxatdan-otish", json={"login": "ali", "parol": "maxfiy123"})
    javob = client.post("/auth/royxatdan-otish", json={"login": "ali", "parol": "boshqa123"})
    assert javob.status_code == 409


def test_qisqa_parol_422(client):
    javob = client.post("/auth/royxatdan-otish", json={"login": "ali", "parol": "123"})
    assert javob.status_code == 422


def test_kirish_token_beradi(client):
    javob = client.post("/auth/kirish", json={"login": "admin", "parol": "admin123"})
    assert javob.status_code == 200
    assert javob.json()["token_turi"] == "bearer"
    assert javob.json()["access_token"]


def test_notogri_parol_401(client):
    javob = client.post("/auth/kirish", json={"login": "admin", "parol": "xato"})
    assert javob.status_code == 401
    assert javob.headers["www-authenticate"] == "Bearer"


def test_men(client, admin_sarlavha):
    javob = client.get("/auth/men", headers=admin_sarlavha)
    assert javob.status_code == 200
    assert javob.json()["login"] == "admin"
    assert javob.json()["rol"] == "admin"


def test_tokensiz_401(client):
    assert client.get("/auth/men").status_code == 401


def test_yaroqsiz_token_401(client):
    assert client.get("/auth/men", headers=sarlavha("yaroqsiz.token.qiymat")).status_code == 401
