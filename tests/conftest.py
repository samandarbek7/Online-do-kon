import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


@pytest.fixture
def sozlamalar(tmp_path) -> Settings:
    """Har bir test uchun alohida SQLite fayl (testlar bir-biriga ta'sir qilmaydi)."""
    return Settings(
        storage="sql",
        database_url=f"sqlite:///{tmp_path / 'test.db'}",
        secret_key="test-secret-key-test-secret-key-test-12345",
        parol_iteratsiya=1000,  # testlar tez ishlashi uchun
        log_daraja="WARNING",
        demo_mahsulotlar=False,
    )


@pytest.fixture
def client(sozlamalar):
    with TestClient(create_app(sozlamalar)) as c:
        yield c


def sarlavha(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_sarlavha(client) -> dict:
    javob = client.post("/auth/kirish", json={"login": "admin", "parol": "admin123"})
    return sarlavha(javob.json()["access_token"])


@pytest.fixture
def mijoz_yaratish(client):
    """Yangi mijozni ro'yxatdan o'tkazib, uning sarlavhasini qaytaruvchi funksiya."""

    def _yarat(login: str = "mijoz1", parol: str = "maxfiy123") -> dict:
        client.post("/auth/royxatdan-otish", json={"login": login, "parol": parol})
        javob = client.post("/auth/kirish", json={"login": login, "parol": parol})
        return sarlavha(javob.json()["access_token"])

    return _yarat


@pytest.fixture
def mahsulot_yaratish(client, admin_sarlavha):
    def _yarat(nomi: str = "Noutbuk", narx: int = 1000, qoldiq: int = 10) -> dict:
        javob = client.post(
            "/mahsulotlar",
            json={"nomi": nomi, "narx": narx, "qoldiq": qoldiq},
            headers=admin_sarlavha,
        )
        assert javob.status_code == 201
        return javob.json()

    return _yarat
