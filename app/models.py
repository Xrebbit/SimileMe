from sqlalchemy import Boolean, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Store(Base):
    __tablename__ = "stores"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    website: Mapped[str] = mapped_column(String(255), nullable=False)

    listings: Mapped[list["ProductListing"]] = relationship(
        back_populates="store",
        cascade="all, delete-orphan",
    )


class ProductListing(Base):
    __tablename__ = "product_listings"

    search_text: Mapped[str] = mapped_column(String(600), default="")
    id: Mapped[int] = mapped_column(primary_key=True)
    store_id: Mapped[int] = mapped_column(ForeignKey("stores.id"), index=True)
    product_name: Mapped[str] = mapped_column(String(255), index=True)
    price: Mapped[float] = mapped_column(Numeric(10, 2, asdecimal=False))
    currency: Mapped[str] = mapped_column(String(3), default="BYN")
    url: Mapped[str] = mapped_column(String(500))
    city: Mapped[str] = mapped_column(String(100), index=True)

    article: Mapped[str | None] = mapped_column(String(50), nullable=True)
    has_store: Mapped[bool] = mapped_column(Boolean, default=False)
    has_delivery: Mapped[bool] = mapped_column(Boolean, default=False)

    store: Mapped["Store"] = relationship(back_populates="listings")