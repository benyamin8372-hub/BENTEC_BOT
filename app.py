from __future__ import annotations

from pathlib import Path
from urllib.parse import quote

import feedparser
import httpx
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
NEWS_TOPICS = {
    "iran": "اخبار ایران",
    "world": "اخبار جهان",
    "technology": "فناوری هوش مصنوعی تکنولوژی",
    "science": "علم و دانش",
    "sports": "ورزش",
}
WEATHER_LABELS = {
    0: "صاف", 1: "عمدتاً صاف", 2: "نیمه‌ابری", 3: "ابری",
    45: "مه‌آلود", 48: "مه یخ‌زن", 51: "نم‌نم باران", 53: "باران ریز",
    55: "باران ریز شدید", 61: "باران سبک", 63: "باران", 65: "باران شدید",
    71: "برف سبک", 73: "برف", 75: "برف شدید", 80: "رگبار پراکنده",
    81: "رگبار", 82: "رگبار شدید", 95: "رعدوبرق", 96: "رعدوبرق و تگرگ",
    99: "رعدوبرق و تگرگ شدید",
}

app = FastAPI(title="BENTECH", description="Persian news and weather website", version="1.0.0")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
async def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "BENTECH website"}


@app.get("/api/news")
async def news(
    topic: str = Query(default="iran", pattern="^(iran|world|technology|science|sports)$"),
    limit: int = Query(default=12, ge=1, le=30),
):
    query = quote(NEWS_TOPICS[topic])
    url = f"https://news.google.com/rss/search?q={query}&hl=fa&gl=IR&ceid=IR:fa"
    try:
        async with httpx.AsyncClient(timeout=12, follow_redirects=True) as client:
            response = await client.get(url, headers={"User-Agent": "BENTECH-Website/1.0"})
            response.raise_for_status()
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail="دریافت خبرها موقتاً ممکن نیست.") from exc

    feed = feedparser.parse(response.text)
    items = []
    for entry in feed.entries[:limit]:
        link = entry.get("link", "")
        if not link.startswith(("https://", "http://")):
            continue
        source = entry.get("source") or {}
        items.append({
            "title": entry.get("title", "بدون عنوان"),
            "url": link,
            "source": source.get("title", "منبع خبری"),
            "published": entry.get("published", ""),
        })
    return {"topic": topic, "count": len(items), "items": items}


@app.get("/api/weather")
async def weather(city: str = Query(min_length=2, max_length=80)):
    try:
        async with httpx.AsyncClient(timeout=12) as client:
            geo = await client.get(
                "https://geocoding-api.open-meteo.com/v1/search",
                params={"name": city, "count": 1, "language": "fa", "format": "json"},
            )
            geo.raise_for_status()
            places = geo.json().get("results") or []
            if not places:
                raise HTTPException(status_code=404, detail="این شهر پیدا نشد.")
            place = places[0]
            response = await client.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": place["latitude"],
                    "longitude": place["longitude"],
                    "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
                    "daily": "temperature_2m_max,temperature_2m_min",
                    "timezone": "auto",
                    "forecast_days": 3,
                },
            )
            response.raise_for_status()
            data = response.json()
    except HTTPException:
        raise
    except (httpx.HTTPError, KeyError, ValueError) as exc:
        raise HTTPException(status_code=502, detail="سرویس هواشناسی موقتاً پاسخ‌گو نیست.") from exc

    current = data.get("current", {})
    daily = data.get("daily", {})
    return {
        "city": place.get("name", city),
        "country": place.get("country", ""),
        "temperature": current.get("temperature_2m"),
        "feels_like": current.get("apparent_temperature"),
        "humidity": current.get("relative_humidity_2m"),
        "wind": current.get("wind_speed_10m"),
        "condition": WEATHER_LABELS.get(current.get("weather_code"), "نامشخص"),
        "weather_code": current.get("weather_code"),
        "high": (daily.get("temperature_2m_max") or [None])[0],
        "low": (daily.get("temperature_2m_min") or [None])[0],
        "forecast": [
            {"date": date, "high": high, "low": low}
            for date, high, low in zip(
                daily.get("time", []),
                daily.get("temperature_2m_max", []),
                daily.get("temperature_2m_min", []),
            )
        ],
        "updated_at": current.get("time"),
    }
