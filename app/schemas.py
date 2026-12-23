from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

City = Literal["Минск", "Брест", "Витебск", "Гомель", "Гродно", "Могилёв"]


class SearchRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    query: str = Field(
        min_length=2,
        max_length=200,
        examples=["тушь для ресниц", "помада", "тональный крем", "шампунь"],
        description="Название косметического товара",
    )
    city: City = Field(description="Город Беларуси")


class ListingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    store: str
    product_name: str
    price: float
    currency: str
    url: str
    city: str
    article: str | None = None
    has_store: bool
    has_delivery: bool


class SearchResponse(BaseModel):
    query: str
    city: str
    count: int
    listings: list[ListingOut]