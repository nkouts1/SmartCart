from datetime import datetime
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.database import get_session
from app.models import PriceObservation, Product
from app.search import normalize_search

router = APIRouter(prefix="/api/v1")
DB = Annotated[Session, Depends(get_session)]
HISTORY_LIMIT = 300


class Offer(BaseModel):
    retailer_id: int
    retailer_name: str
    price_cents: int
    observed_at: datetime
    source_name: str
    sales_channel: str
    data_kind: Literal["synthetic"]


class ProductItem(BaseModel):
    id: int
    name: str
    brand: str
    category: str
    quantity: str
    unit: str
    data_kind: Literal["synthetic"] = "synthetic"
    offers: list[Offer]
    best_price_cents: int | None


class ProductPage(BaseModel):
    items: list[ProductItem]
    total: int
    page: int
    page_size: int
    data_kind: Literal["synthetic"] = "synthetic"


class ProductDetail(ProductItem):
    history: list[Offer]
    history_limit: int = HISTORY_LIMIT
    history_has_more: bool


def offer_from(observation: PriceObservation) -> Offer:
    return Offer(
        retailer_id=observation.retailer_id,
        retailer_name=observation.retailer.name,
        price_cents=observation.price_cents,
        observed_at=observation.observed_at,
        source_name=observation.source.name,
        sales_channel=observation.sales_channel,
        data_kind=observation.source.data_kind,
    )


def product_from(product: Product, offers: list[Offer]) -> ProductItem:
    return ProductItem(
        id=product.id,
        name=product.name,
        brand=product.brand,
        category=product.category,
        quantity=format(product.quantity.normalize(), "f"),
        unit=product.unit,
        offers=offers,
        best_price_cents=min((o.price_cents for o in offers), default=None),
    )


def latest_offers(session: Session, product_ids: list[int]) -> dict[int, list[Offer]]:
    result: dict[int, list[Offer]] = {product_id: [] for product_id in product_ids}
    if not product_ids:
        return result
    ranked = (
        select(
            PriceObservation.id,
            func.row_number()
            .over(
                partition_by=(
                    PriceObservation.product_id,
                    PriceObservation.retailer_id,
                    PriceObservation.sales_channel,
                ),
                order_by=(
                    PriceObservation.observed_at.desc(),
                    PriceObservation.id.desc(),
                ),
            )
            .label("rank"),
        )
        .where(PriceObservation.product_id.in_(product_ids))
        .subquery()
    )
    observations = session.scalars(
        select(PriceObservation)
        .join(ranked, ranked.c.id == PriceObservation.id)
        .where(ranked.c.rank == 1)
        .options(
            joinedload(PriceObservation.source), joinedload(PriceObservation.retailer)
        )
        .order_by(PriceObservation.price_cents, PriceObservation.retailer_id)
    )
    for observation in observations:
        result[observation.product_id].append(offer_from(observation))
    return result


@router.get("/products", response_model=ProductPage)
def products(
    session: DB,
    q: Annotated[str, Query(max_length=100)] = "",
    category: Annotated[str | None, Query(max_length=80)] = None,
    page: Annotated[int, Query(ge=1, le=10000)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 12,
) -> ProductPage:
    filters = []
    term = normalize_search(q)
    if term:
        filters.append(Product.search_text.contains(term, autoescape=True))
    if category:
        filters.append(Product.category == category)
    total = (
        session.scalar(select(func.count()).select_from(Product).where(*filters)) or 0
    )
    selected = list(
        session.scalars(
            select(Product)
            .where(*filters)
            .order_by(Product.id)
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    )
    offers = latest_offers(session, [p.id for p in selected])
    return ProductPage(
        items=[product_from(p, offers[p.id]) for p in selected],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/categories")
def categories(session: DB) -> dict[str, list[str]]:
    return {
        "items": list(
            session.scalars(
                select(Product.category).distinct().order_by(Product.category)
            )
        )
    }


@router.get("/products/{product_id}", response_model=ProductDetail)
def detail(product_id: int, session: DB) -> ProductDetail:
    product = session.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    item = product_from(product, latest_offers(session, [product_id])[product_id])
    history = list(
        session.scalars(
            select(PriceObservation)
            .where(PriceObservation.product_id == product_id)
            .options(
                joinedload(PriceObservation.source),
                joinedload(PriceObservation.retailer),
            )
            .order_by(PriceObservation.observed_at.desc(), PriceObservation.id.desc())
            .limit(HISTORY_LIMIT + 1)
        )
    )
    return ProductDetail(
        **item.model_dump(),
        history=[offer_from(o) for o in history[:HISTORY_LIMIT]],
        history_has_more=len(history) > HISTORY_LIMIT,
    )
