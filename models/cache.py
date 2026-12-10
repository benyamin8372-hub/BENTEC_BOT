import asyncio
import time
from collections import OrderedDict
from dataclasses import dataclass
from typing import Any

@dataclass
class CacheEntry:
    value: Any
    expires_at: float

class TTLCache:
    """Async-safe in-memory TTL cache with bounded LRU eviction."""
    def __init__(self, max_entries=256):
        self.max_entries = max(1, max_entries)
        self._entries = OrderedDict()
        self._lock = asyncio.Lock()
    async def get(self, key):
        async with self._lock:
            entry = self._entries.get(key)
            if entry is None: return None
            if entry.expires_at <= time.monotonic():
                self._entries.pop(key, None)
                return None
            self._entries.move_to_end(key)
            return entry.value
    async def set(self, key, value, ttl):
        if ttl <= 0: return
        async with self._lock:
            self._entries[key] = CacheEntry(value, time.monotonic() + ttl)
            self._entries.move_to_end(key)
            while len(self._entries) > self.max_entries: self._entries.popitem(last=False)
    async def clear(self):
        async with self._lock: self._entries.clear()

cache = TTLCache()
