import asyncio
from models.cache import TTLCache

def test_cache_expiry(monkeypatch):
    cache=TTLCache()
    now=[100.0]
    monkeypatch.setattr("models.cache.time.monotonic",lambda:now[0])
    async def run():
        await cache.set("key",{"value":1},5)
        assert await cache.get("key")=={"value":1}
        now[0]=106
        assert await cache.get("key") is None
    asyncio.run(run())

def test_cache_lru_zero_ttl_and_clear():
    cache=TTLCache(max_entries=1)
    async def run():
        await cache.set("skip","v",0)
        await cache.set("one",1,20)
        await cache.set("two",2,20)
        assert await cache.get("one") is None
        assert await cache.get("two")==2
        await cache.clear()
        assert await cache.get("two") is None
    asyncio.run(run())
