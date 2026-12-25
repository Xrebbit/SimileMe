import asyncio
import re

import httpx
from bs4 import BeautifulSoup
from sqlalchemy import delete, select

from app.database import SessionLocal, init_db
from app.models import ProductListing, Store

SITEMAP_INDEX = "https://cravt.by/sitemap.xml"
PRODUCT_URL = re.compile(r"/([^/]+)-(\d+)-p$")


def parse_product(html: str) -> tuple[str, float] | None:
    soup = BeautifulSoup(html, "html.parser")
    features = soup.select_one(".product-detail-features")
    if features is None or "Нет в наличии" in features.get_text(" ", strip=True):
        return None
    title = features.select_one("h1")
    price = features.select_one(".product-price__current span")
    if title is None or price is None:
        return None
    brand = features.select_one(".product-brand-row")
    kind = features.select_one(".product-title-row span.h3")
    parts = [tag.get_text(" ", strip=True) for tag in (kind, brand, title) if tag]
    value = re.sub(r"\s", "", price.get_text()).replace(",", ".")
    try:
        return " ".join(parts), float(value)
    except ValueError:
        return None


async def fetch_locations(client: httpx.AsyncClient, url: str) -> list[str]:
    response = await client.get(url)
    response.raise_for_status()
    return re.findall(r"<loc>(.*?)</loc>", response.text)


async def main() -> None:
    await init_db()
    urls: dict[str, None] = {}
    async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
        for sitemap in await fetch_locations(client, SITEMAP_INDEX):
            urls.update(dict.fromkeys(await fetch_locations(client, sitemap)))

    async with SessionLocal() as session:
        store = await session.scalar(select(Store).where(Store.name == "Кравт"))
        if store is None:
            store = Store(name="Кравт", website="https://cravt.by")
            session.add(store)
            await session.flush()
        await session.execute(
            delete(ProductListing).where(ProductListing.store_id == store.id)
        )
        count = 0
        for url in urls:
            match = PRODUCT_URL.search(url)
            if match is None:
                continue
            slug, article = match.groups()
            session.add(
                ProductListing(
                    store_id=store.id,
                    url=url,
                    product_name=slug[:255],
                    search_text=slug.lower(),
                    price=0,
                    currency="BYN",
                    city="",
                    article=article,
                    has_delivery=True,
                )
            )
            count += 1
        await session.commit()
    print(f"Загружено товаров: {count}")


if __name__ == "__main__":
    asyncio.run(main())