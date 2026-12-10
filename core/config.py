import os
from dataclasses import dataclass
from functools import lru_cache

def _positive_int(name: str, default: int) -> int:
    try:
        value = int(os.getenv(name, str(default)))
        return value if value > 0 else default
    except (TypeError, ValueError):
        return default

@dataclass(frozen=True)
class Settings:
    app_name: str = "BENTECH"
    log_level: str = "INFO"
    news_cache_ttl: int = 300
    weather_cache_ttl: int = 600
    cache_max_entries: int = 256
    request_timeout: float = 12.0

    @classmethod
    def from_env(cls):
        level = os.getenv("LOG_LEVEL", "INFO").upper()
        if level not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
            level = "INFO"
        try:
            timeout = float(os.getenv("REQUEST_TIMEOUT", "12"))
            if timeout <= 0: timeout = 12.0
        except ValueError:
            timeout = 12.0
        return cls(os.getenv("APP_NAME", "BENTECH"), level, _positive_int("NEWS_CACHE_TTL", 300), _positive_int("WEATHER_CACHE_TTL", 600), _positive_int("CACHE_MAX_ENTRIES", 256), timeout)

@lru_cache(maxsize=1)
def get_settings():
    return Settings.from_env()
