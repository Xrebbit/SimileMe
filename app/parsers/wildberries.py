import asyncio
import logging

import httpx

from app.config import settings
from app.parsers.base import BaseParser, ParsedItem

logger = logging.getLogger(__name__)


class WildberriesParser(BaseParser):
    search_url = "https://search.wb.ru/exactmatch/ru/common/v18/search"

    async def search(self, query: str, city: str) -> list[ParsedItem]:
        params = {
            "appType": 1,
            "curr": "byn",
            "dest": settings.wb_dest,
            "lang": "ru",
            "page": 1,
            "query": query,
            "resultset": "catalog",
            "sort": "popular",
            "spp": 30,
        }
        async with httpx.AsyncClient(
            timeout=settings.request_timeout_seconds,
            headers={"User-Agent": "Mozilla/5.0"},
        ) as client:
            for attempt in range(3):
                response = await client.get(self.search_url, params=params)
                if response.status_code != 429:
                    break
                await asyncio.sleep(attempt + 1)
            response.raise_for_status()
            data = response.json()

        products = data.get("products") or data.get("data", {}).get("products", [])
        if not products:
            logger.warning("Wildberries не вернул товаров по запросу %s", query)

        items = []
        for product in products[:20]:
            price = self._get_price(product)
            if price is None:
                continue
            article = str(product["id"])
            items.append(
                ParsedItem(
                    store="Wildberries",
                    product_name=f"{product.get('brand', '')} {product['name']}".strip(),
                    price=price,
                    url=f"https://www.wildberries.by/catalog/{article}/detail.aspx",
                    city=city,
                    has_store=False,
                    has_delivery=True,
                    article=article,
                )
            )
        return items

    @staticmethod
    def _get_price(product: dict) -> float | None:
        for size in product.get("sizes", []):
            value = size.get("price", {}).get("product")
            if value:
                return value / 100
        return None