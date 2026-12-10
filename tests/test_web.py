from fastapi.testclient import TestClient
from app import app
client = TestClient(app)

def test_health_endpoint():
    r=client.get("/api/health")
    assert r.status_code==200 and r.json()["status"]=="ok"

def test_homepage_serves_persian_rtl_site():
    r=client.get("/")
    assert r.status_code==200 and 'lang="fa" dir="rtl"' in r.text and "BENTECH" in r.text

def test_news_rejects_unknown_topic_with_persian_error():
    r=client.get("/api/news?topic=unknown")
    assert r.status_code==422 and r.json()["message"]=="اطلاعات ارسالی معتبر نیست."

def test_weather_rejects_too_short_city_name_with_persian_error():
    r=client.get("/api/weather?city=a")
    assert r.status_code==422 and r.json()["details"][0]["message"]=="طول مقدار واردشده مجاز نیست."

def test_openapi_docs_have_persian_endpoint_descriptions():
    r=client.get("/openapi.json")
    schema=r.json()
    assert r.status_code==200
    assert schema["info"]["description"].startswith("رابط برنامه‌نویسی")
    assert schema["paths"]["/api/news"]["get"]["summary"]=="دریافت خبرهای دسته‌بندی‌شده"
    assert schema["paths"]["/api/weather"]["get"]["description"].startswith("وضعیت فعلی")

def test_request_id_is_returned():
    r=client.get("/api/health",headers={"X-Request-ID":"test-request-123"})
    assert r.headers["X-Request-ID"]=="test-request-123"
