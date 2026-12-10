from urllib.parse import quote
import feedparser
import httpx
from fastapi import HTTPException
from core.config import get_settings
from models.cache import cache
from schemas.news import NewsItem, NewsResponse

NEWS_TOPICS = {"iran": "اخبار ایران", "world": "اخبار جهان", "technology": "فناوری هوش مصنوعی تکنولوژی", "science": "علم و دانش", "sports": "ورزش"}

async def fetch_feed(url):
    settings = get_settings()
    async with httpx.AsyncClient(timeout=settings.request_timeout, follow_redirects=True) as client:
        response = await client.get(url, headers={"User-Agent": "BENTECH-Website/2.0"})
        response.raise_for_status()
        return response.text

async def get_news(topic, limit):
    key = f"news:{topic}:{limit}"
    cached = await cache.get(key)
    if cached is not None: return cached
    url = f"https://news.google.com/rss/search?q={quote(NEWS_TOPICS[topic])}&hl=fa&gl=IR&ceid=IR:fa"
    try:
        raw = await fetch_feed(url)
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail="دریافت خبرها موقتاً ممکن نیست.") from exc
    parsed = feedparser.parse(raw)
    items = []
    for entry in parsed.entries[:limit]:
        link = entry.get("link", "")
        if not link.startswith(("https://", "http://")): continue
        source = entry.get("source") or {}
        items.append(NewsItem(title=entry.get("title") or "بدون عنوان", url=link, source=source.get("title", "منبع خبری"), published=entry.get("published", "")))
    result = NewsResponse(topic=topic, count=len(items), items=items)
    await cache.set(key, result, get_settings().news_cache_ttl)
    return result
