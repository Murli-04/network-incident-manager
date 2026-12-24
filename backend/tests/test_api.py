from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == "Network Incident Manager API is running"


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_alerts_without_login():
    # Without token, alerts API should give 401.
    response = client.get("/alerts")
    assert response.status_code == 401


def test_register_and_login():
    # Register a test user. If already exists, that is also fine.
    client.post(
        "/register",
        json={
            "name": "Test User",
            "email": "test@example.com",
            "password": "test1234",
        },
    )

    # Login with same user.
    response = client.post(
        "/login",
        data={"username": "test@example.com", "password": "test1234"},
    )
    assert response.status_code == 200
    assert "access_token" in response.json()