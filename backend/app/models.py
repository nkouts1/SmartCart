from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

SCHEMA_REVISION = "0001_catalog"


class Base(DeclarativeBase):
    pass


class Product(Base):
    __tablename__ = "products"
    id: Mapped[int] = mapped_column(primary_key=True)
    sku: Mapped[str] = mapped_column(String(80), unique=True)
    name: Mapped[str] = mapped_column(String(200))
    brand: Mapped[str] = mapped_column(String(100))
    category: Mapped[str] = mapped_column(String(80), index=True)
    quantity: Mapped[Decimal] = mapped_column(Numeric(10, 3))
    unit: Mapped[str] = mapped_column(String(12))
    search_text: Mapped[str] = mapped_column(String(400))
    __table_args__ = (
        CheckConstraint("quantity > 0", name="product_quantity_positive"),
    )


class Retailer(Base):
    __tablename__ = "retailers"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(80), unique=True)
    name: Mapped[str] = mapped_column(String(120))


class DataSource(Base):
    __tablename__ = "data_sources"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(80), unique=True)
    name: Mapped[str] = mapped_column(String(120))
    data_kind: Mapped[str] = mapped_column(String(20))
    license: Mapped[str] = mapped_column(String(120))
    __table_args__ = (
        CheckConstraint("data_kind = 'synthetic'", name="source_synthetic_only"),
    )


class PriceObservation(Base):
    __tablename__ = "price_observations"
    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT")
    )
    retailer_id: Mapped[int] = mapped_column(
        ForeignKey("retailers.id", ondelete="RESTRICT")
    )
    source_id: Mapped[int] = mapped_column(
        ForeignKey("data_sources.id", ondelete="RESTRICT")
    )
    external_id: Mapped[str] = mapped_column(String(120))
    price_cents: Mapped[int] = mapped_column(Integer)
    observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    sales_channel: Mapped[str] = mapped_column(String(30))
    source: Mapped[DataSource] = relationship()
    retailer: Mapped[Retailer] = relationship()
    __table_args__ = (
        CheckConstraint("price_cents > 0", name="price_positive"),
        CheckConstraint(
            "sales_channel IN ('physical_store', 'eshop', 'click_collect', 'marketplace')",
            name="valid_sales_channel",
        ),
        UniqueConstraint(
            "source_id", "external_id", name="uq_source_external_observation"
        ),
        Index(
            "ix_price_product_retailer_time", "product_id", "retailer_id", "observed_at"
        ),
    )
