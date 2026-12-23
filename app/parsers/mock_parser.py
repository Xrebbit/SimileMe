import random
from typing import get_args
from urllib.parse import quote_plus

from app.parsers.base import BaseParser, ParsedItem
from app.schemas import City

ALL_CITIES = frozenset(get_args(City))


class MockParser(BaseParser):
    def __init__(
        self,
        store_name: str,
        website: str,
        store_cities: frozenset[str] = frozenset(),
        with_article: bool = False,
    ) -> None:
        self.store_name = store_name
        self.website = website
        self.store_cities = store_cities
        self.with_article = with_article

    async def search(self, query: str, city: str) -> list[ParsedItem]:
        return [
            self._build_item(query, city, number)
            for number in range(1, random.randint(1, 3) + 1)
        ]

    def _build_item(self, query: str, city: str, number: int) -> ParsedItem:
        article = str(random.randint(10_000_000, 999_999_999)) if self.with_article else None
        return ParsedItem(
            store=self.store_name,
            product_name=f"{query.capitalize()}, вариант {number}",
            price=round(random.uniform(8, 90), 2),
            url=f"{self.website}/search?q={quote_plus(query)}",
            city=city,
            has_store=city in self.store_cities,
            has_delivery=True,
            article=article,
        )


MOCK_PARSERS: list[BaseParser] = [
    MockParser("Мила", "https://mila.by", ALL_CITIES),
    MockParser("Золотое Яблоко", "https://goldapple.by", frozenset({"Минск"})),
    MockParser("Кравт", "https://cravt.by", frozenset({"Минск"})),
    MockParser("Wildberries", "https://www.wildberries.by", with_article=True),
    MockParser("Ozon", "https://ozon.by", with_article=True),
]