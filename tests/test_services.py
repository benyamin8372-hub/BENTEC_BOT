import asyncio
from unittest.mock import AsyncMock
import httpx
import pytest
from fastapi import HTTPException
from core.config import Settings, get_settings
from models.cache import cache
from services import news, weather

@pytest.fixture(autouse=True)
def reset_state():
    asyncio.run(cache.clear())
    get_settings.cache_clear()
    yield
    asyncio.run(cache.clear())

def test_news_parses_feed_and_uses_cache(monkeypatch):
    xml='<?xml version="1.0"?><rss version="2.0"><channel><item><title>خبر آزمایشی</title><link>https://example.com/story</link><source>خبرگزاری نمونه</source></item><item><title>bad</title><link>javascript:alert(1)</link></item></channel></rss>'
    fetch=AsyncMock(return_value=xml)
    monkeypatch.setattr(news,"fetch_feed",fetch)
    async def run():
        first=await news.get_news("iran",10)
        second=await news.get_news("iran",10)
        assert first.count==1 and first.items[0].title=="خبر آزمایشی"
        assert second==first
        fetch.assert_awaited_once()
    asyncio.run(run())

def test_news_fetch_uses_mock_http_transport(monkeypatch):
    original=httpx.AsyncClient
    def client_factory(*args,**kwargs):
        kwargs["transport"]=httpx.MockTransport(lambda request:httpx.Response(200,text="<rss><channel/></rss>"))
        return original(*args,**kwargs)
    monkeypatch.setattr(news.httpx,"AsyncClient",client_factory)
    assert asyncio.run(news.fetch_feed("https://example.test/rss"))=="<rss><channel/></rss>"

def test_news_upstream_error_is_sanitized(monkeypatch):
    monkeypatch.setattr(news,"fetch_feed",AsyncMock(side_effect=httpx.ConnectError("internal detail")))
    async def run():
        with pytest.raises(HTTPException) as error: await news.get_news("world",5)
        assert error.value.status_code==502 and "internal detail" not in error.value.detail
    asyncio.run(run())

def test_weather_maps_payload_and_uses_cache(monkeypatch):
    payload=({"name":"تهران","country":"ایران"},{"current":{"temperature_2m":22,"apparent_temperature":21,"relative_humidity_2m":40,"wind_speed_10m":8,"weather_code":0,"time":"2026-12-10T10:00"},"daily":{"time":["2026-12-10","2026-12-11"],"temperature_2m_max":[24,23],"temperature_2m_min":[12,11]}})
    fetch=AsyncMock(return_value=payload)
    monkeypatch.setattr(weather,"fetch_weather_data",fetch)
    async def run():
        first=await weather.get_weather(" تهران ")
        second=await weather.get_weather("تهران")
        assert first.city=="تهران" and first.condition=="صاف" and first.forecast[0].high==24
        assert second==first
        fetch.assert_awaited_once()
    asyncio.run(run())

def test_weather_fetch_uses_mock_http_transport(monkeypatch):
    original=httpx.AsyncClient
    calls=[]
    def handler(request):
        calls.append(request.url.host)
        if "geocoding" in request.url.host:
            return httpx.Response(200,json={"results":[{"name":"Tehran","country":"Iran","latitude":35.7,"longitude":51.4}]})
        return httpx.Response(200,json={"current":{"temperature_2m":20},"daily":{"time":[],"temperature_2m_max":[],"temperature_2m_min":[]}})
    def client_factory(*args,**kwargs):
        kwargs["transport"]=httpx.MockTransport(handler)
        return original(*args,**kwargs)
    monkeypatch.setattr(weather.httpx,"AsyncClient",client_factory)
    place,data=asyncio.run(weather.fetch_weather_data("Tehran"))
    assert place["name"]=="Tehran" and data["current"]["temperature_2m"]==20
    assert len(calls)==2

def test_weather_not_found_is_preserved(monkeypatch):
    monkeypatch.setattr(weather,"fetch_weather_data",AsyncMock(side_effect=HTTPException(404,"این شهر پیدا نشد.")))
    async def run():
        with pytest.raises(HTTPException) as error: await weather.get_weather("ناموجود")
        assert error.value.status_code==404
    asyncio.run(run())

def test_weather_upstream_error_is_sanitized(monkeypatch):
    monkeypatch.setattr(weather,"fetch_weather_data",AsyncMock(side_effect=httpx.ConnectError("secret host")))
    async def run():
        with pytest.raises(HTTPException) as error: await weather.get_weather("تهران")
        assert error.value.status_code==502 and "secret host" not in error.value.detail
    asyncio.run(run())

def test_settings_env_fallbacks(monkeypatch):
    monkeypatch.setenv("NEWS_CACHE_TTL","45")
    monkeypatch.setenv("WEATHER_CACHE_TTL","0")
    monkeypatch.setenv("CACHE_MAX_ENTRIES","invalid")
    monkeypatch.setenv("LOG_LEVEL","VERBOSE")
    monkeypatch.setenv("REQUEST_TIMEOUT","-1")
    s=Settings.from_env()
    assert s.news_cache_ttl==45 and s.weather_cache_ttl==600
    assert s.cache_max_entries==256 and s.log_level=="INFO" and s.request_timeout==12
