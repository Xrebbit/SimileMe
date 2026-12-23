from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(slots=True)
class ParsedItem:
    store: str
    product_name: str
    price: float
    url: str
    city: str
    has_store: bool
    has_delivery: bool
    currency: str = "BYN"
    article: str | None = None


class BaseParser(ABC):
    @abstractmethod
    async def search(self, query: str, city: str) -> list[ParsedItem]:
        raise NotImplementedError