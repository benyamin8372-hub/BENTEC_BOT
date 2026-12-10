import httpx
from fastapi import HTTPException
from core.config import get_settings
from models.cache import cache
from schemas.weather import ForecastDay, WeatherResponse

WEATHER_LABELS = {0:"صاف",1:"عمدتاً صاف",2:"نیمه‌ابری",3:"ابری",45:"مه‌آلود",48:"مه یخ‌زن",51:"نم‌نم باران",53:"باران ریز",55:"باران ریز شدید",61:"باران سبک",63:"باران",65:"باران شدید",71:"برف سبک",73:"برف",75:"برف شدید",80:"رگبار پراکنده",81:"رگبار",82:"رگبار شدید",95:"رعدوبرق",96:"رعدوبرق و تگرگ",99:"رعدوبرق و تگرگ شدید"}

async def fetch_weather_data(city):
    settings = get_settings()
    async with httpx.AsyncClient(timeout=settings.request_timeout) as client:
        geo = await client.get("https://geocoding-api.open-meteo.com/v1/search", params={"name":city,"count":1,"language":"fa","format":"json"})
        geo.raise_for_status()
        places = geo.json().get("results") or []
        if not places: raise HTTPException(status_code=404, detail="این شهر پیدا نشد.")
        place = places[0]
        response = await client.get("https://api.open-meteo.com/v1/forecast", params={"latitude":place["latitude"],"longitude":place["longitude"],"current":"temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m","daily":"temperature_2m_max,temperature_2m_min","timezone":"auto","forecast_days":3})
        response.raise_for_status()
        return place, response.json()

async def get_weather(city):
    normalized = city.strip()
    key = f"weather:{normalized.casefold()}"
    cached = await cache.get(key)
    if cached is not None: return cached
    try:
        place, data = await fetch_weather_data(normalized)
    except HTTPException: raise
    except (httpx.HTTPError, KeyError, ValueError, TypeError) as exc:
        raise HTTPException(status_code=502, detail="سرویس هواشناسی موقتاً پاسخ‌گو نیست.") from exc
    current, daily = data.get("current", {}), data.get("daily", {})
    code = current.get("weather_code")
    result = WeatherResponse(city=place.get("name", normalized), country=place.get("country", ""), temperature=current.get("temperature_2m"), feels_like=current.get("apparent_temperature"), humidity=current.get("relative_humidity_2m"), wind=current.get("wind_speed_10m"), condition=WEATHER_LABELS.get(code, "نامشخص"), weather_code=code, high=(daily.get("temperature_2m_max") or [None])[0], low=(daily.get("temperature_2m_min") or [None])[0], forecast=[ForecastDay(date=d, high=h, low=l) for d,h,l in zip(daily.get("time", []),daily.get("temperature_2m_max", []),daily.get("temperature_2m_min", []))], updated_at=current.get("time"))
    await cache.set(key, result, get_settings().weather_cache_ttl)
    return result
