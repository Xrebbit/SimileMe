import asyncio

import httpx
from sqlalchemy import select

from app.database import SessionLocal
from app.importer import parse_product
from app.models import ProductListing, Store
from app.parsers.base import BaseParser, ParsedItem

LETTERS = str.maketrans({
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "e",
    "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m",
    "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
    "ф": "f", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "shch",
    "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
})

class CravtParser(BaseParser):
    async def search(self, query: str, city: str) -> list[ParsedItem]:
        statement = select(ProductListing).join(Store).where(Store.name == "Кравт")
        for word in query.casefold().translate(LETTERS).split():
            statement = statement.where(
                ProductListing.search_text.contains(word, autoescape=True)
            )
        async with SessionLocal() as session:
            found = await session.scalars(
                statement.order_by(ProductListing.id.desc()).limit(15)
            )
            listings = found.all()

        items = []
        async with httpx.AsyncClient(timeout=10, follow_redirects=True) as client:
            for listing in listings:
                try:
                    page = await client.get(listing.url)
                    page.raise_for_status()
                except httpx.HTTPError:
                    continue
                product = parse_product(page.text)
                if product is None:
                    continue
                name, price = product
                items.append(
                    ParsedItem(
                        store="Кравт",
                        product_name=name,
                        price=price,
                        url=listing.url,
                        city=city,
                        has_store=city == "Минск",
                        has_delivery=True,
                        article=listing.article,
                    )
                )

                if len(items) == 5:
                    break

                await asyncio.sleep(0.5)
        return items