import hashlib
import logging

from cachetools import TTLCache

from app.config import settings

logger = logging.getLogger(__name__)

_command_cache: TTLCache | None = None


def _get_cache() -> TTLCache:
    global _command_cache
    if _command_cache is None:
        _command_cache = TTLCache(
            maxsize=settings.cache_max_size,
            ttl=settings.cache_ttl_seconds,
        )
    return _command_cache


def make_cache_key(text: str) -> str:
    normalized = text.strip().lower()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def get_cached(text: str) -> dict | None:
    key = make_cache_key(text)
    result = _get_cache().get(key)
    if result is not None:
        logger.debug("Cache hit for text=%r", text[:50])
    return result


def set_cached(text: str, result: dict) -> None:
    key = make_cache_key(text)
    _get_cache()[key] = result
