from fastapi.testclient import TestClient

from app import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_homepage_serves_persian_rtl_site():
    response = client.get("/")
    assert response.status_code == 200
    assert 'lang="fa" dir="rtl"' in response.text
    assert "BENTECH" in response.text


def test_news_rejects_unknown_topic():
    response = client.get("/api/news?topic=unknown")
    assert response.status_code == 422


def test_weather_rejects_too_short_city_name():
    response = client.get("/api/weather?city=a")
    assert response.status_code == 422
