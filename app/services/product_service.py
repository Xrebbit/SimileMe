import asyncio
import logging
import time

from app.config import settings
from app.parsers.base import BaseParser, ParsedItem
from app.parsers.cravt import CravtParser

PARSERS: list[BaseParser] = [CravtParser()]

logger = logging.getLogger(__name__)

_cache: dict[tuple[str, str], tuple[float, list[ParsedItem]]] = {}


async def search_products(query: str, city: str) -> list[ParsedItem]:
    key = (query.strip().casefold(), city)
    cached = _cache.get(key)
    if cached and time.monotonic() - cached[0] < settings.cache_ttl_seconds:
        return cached[1]

    results = await asyncio.gather(
        *(parser.search(query, city) for parser in PARSERS),
        return_exceptions=True,
    )

    items: list[ParsedItem] = []
    for parser, result in zip(PARSERS, results):
        if isinstance(result, BaseException):
            logger.error("%s: %r", type(parser).__name__, result)
            continue
        items.extend(result)

    items.sort(key=lambda item: item.price)
    if items:
        _cache[key] = (time.monotonic(), items)
    return items