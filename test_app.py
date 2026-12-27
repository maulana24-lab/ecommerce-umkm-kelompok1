import pytest
from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_home_endpoint(client):
    """Memastikan endpoint utama (/) mengembalikan status 200 dan info layanan."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.get_json()
    assert data["layanan"] == "E-Commerce UMKM Lokal"
    assert data["status"] == "aktif"


def test_checkout_validation_error(client):
    """Memastikan POST /checkout menolak request tanpa field 'email' dan 'items' (400)."""
    response = client.post("/checkout", json={})
    assert response.status_code == 400
    data = response.get_json()
    assert "error" in data