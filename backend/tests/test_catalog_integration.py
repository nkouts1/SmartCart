from datetime import UTC, datetime, timedelta
from unittest.mock import patch

import pytest
from app.main import app
from app.models import SCHEMA_REVISION, PriceObservation
from app.seed import seed
from conftest import migrate
from fastapi.testclient import TestClient
from sqlalchemy import insert, select, text
from sqlalchemy.exc import DBAPIError, IntegrityError


def test_migration_and_readiness(schema_engine):
    client = TestClient(app)
    with patch("app.main.get_engine", return_value=schema_engine):
        assert client.get("/readyz").status_code == 503
        migrate(schema_engine)
        migrate(schema_engine)
        assert client.get("/readyz").status_code == 200
    with schema_engine.connect() as connection:
        assert (
            connection.scalar(text("SELECT version_num FROM alembic_version"))
            == SCHEMA_REVISION
        )


def test_seed_is_idempotent_and_preserves_timestamps(catalog_engine):
    with catalog_engine.connect() as connection:
        before = list(
            connection.execute(
                select(
                    PriceObservation.id,
                    PriceObservation.price_cents,
                    PriceObservation.observed_at,
                ).order_by(PriceObservation.id)
            )
        )
    assert seed(catalog_engine) == {
        "products": 100,
        "retailers": 3,
        "price_observations": 282,
    }
    with catalog_engine.connect() as connection:
        after = list(
            connection.execute(
                select(
                    PriceObservation.id,
                    PriceObservation.price_cents,
                    PriceObservation.observed_at,
                ).order_by(PriceObservation.id)
            )
        )
    assert before == after


def test_search_pagination_and_categories(api):
    page = api.get("/api/v1/products").json()
    assert page["total"] == 100
    assert len(page["items"]) == 12
    assert page["data_kind"] == "synthetic"
    assert api.get("/api/v1/products?q=ΓΑΛΑ").json()["total"] == 5
    assert api.get("/api/v1/products?q=γάλα").json()["total"] == 5
    for query in ("%", "_", "does-not-exist", "' OR 1=1 --"):
        assert api.get("/api/v1/products", params={"q": query}).json()["total"] == 0
    categories = api.get("/api/v1/categories").json()["items"]
    assert len(categories) == 5
    assert (
        api.get("/api/v1/products", params={"category": categories[0]}).json()["total"]
        == 20
    )
    next_page = api.get("/api/v1/products?page=2").json()
    assert set(p["id"] for p in page["items"]).isdisjoint(
        p["id"] for p in next_page["items"]
    )
    assert api.get("/api/v1/products?page=10000").json()["items"] == []
    assert api.get("/api/v1/products/10000").status_code == 404


def test_unknown_prices_are_not_zero_and_provenance_is_explicit(api):
    unknown = api.get("/api/v1/products/100").json()
    assert unknown["offers"] == []
    assert unknown["best_price_cents"] is None
    product = api.get("/api/v1/products/1").json()
    assert len(product["offers"]) == 2
    for offer in product["offers"]:
        assert offer["price_cents"] > 0
        assert offer["data_kind"] == "synthetic"
        assert offer["source_name"] == "SmartCart synthetic fixture v1"
        assert offer["sales_channel"] == "physical_store"
        assert datetime.fromisoformat(offer["observed_at"]).tzinfo is not None


def test_latest_price_and_history_are_both_retained(api, catalog_engine):
    first = api.get("/api/v1/products/1").json()
    offer = first["offers"][0]
    with catalog_engine.begin() as connection:
        connection.execute(
            insert(PriceObservation).values(
                product_id=1,
                retailer_id=offer["retailer_id"],
                source_id=1,
                external_id="test-new-observation",
                price_cents=offer["price_cents"] + 20,
                observed_at=datetime.now(UTC) + timedelta(seconds=1),
                sales_channel="physical_store",
            )
        )
    product = api.get("/api/v1/products/1").json()
    latest = next(
        o for o in product["offers"] if o["retailer_id"] == offer["retailer_id"]
    )
    assert latest["price_cents"] == offer["price_cents"] + 20
    assert len(product["history"]) == len(first["history"]) + 1
    assert any(o["price_cents"] == offer["price_cents"] for o in product["history"])
    seed(catalog_engine)
    assert len(api.get("/api/v1/products/1").json()["history"]) == len(
        product["history"]
    )


@pytest.mark.parametrize("price", [0, -1, None])
def test_price_constraints(catalog_engine, price):
    with pytest.raises(IntegrityError), catalog_engine.begin() as connection:
        connection.execute(
            insert(PriceObservation).values(
                product_id=1,
                retailer_id=1,
                source_id=1,
                external_id="bad-price",
                price_cents=price,
                observed_at=datetime.now(UTC),
                sales_channel="physical_store",
            )
        )


def test_foreign_keys(catalog_engine):
    with pytest.raises(IntegrityError), catalog_engine.begin() as connection:
        connection.execute(
            insert(PriceObservation).values(
                product_id=99999,
                retailer_id=1,
                source_id=1,
                external_id="bad-product",
                price_cents=100,
                observed_at=datetime.now(UTC),
                sales_channel="physical_store",
            )
        )


@pytest.mark.parametrize(
    "statement",
    [
        "UPDATE price_observations SET price_cents=1 WHERE id=1",
        "DELETE FROM price_observations WHERE id=1",
    ],
)
def test_price_observations_are_append_only(catalog_engine, statement):
    with pytest.raises(DBAPIError), catalog_engine.begin() as connection:
        connection.execute(text(statement))


def test_history_limit_is_explicit(api, catalog_engine):
    with catalog_engine.begin() as connection:
        connection.execute(
            insert(PriceObservation),
            [
                dict(
                    product_id=1,
                    retailer_id=1,
                    source_id=1,
                    external_id=f"history-{i}",
                    price_cents=200 + i,
                    observed_at=datetime.now(UTC) + timedelta(seconds=i),
                    sales_channel="physical_store",
                )
                for i in range(301)
            ],
        )
    detail = api.get("/api/v1/products/1").json()
    assert detail["history_has_more"] is True
    assert detail["history_limit"] == len(detail["history"]) == 300


def test_failed_seed_rolls_back_whole_import(schema_engine):
    migrate(schema_engine)
    from app.models import DataSource, Retailer, Product
    from sqlalchemy import func

    with patch(
        "app.seed.normalize_search",
        side_effect=RuntimeError("simulated invalid fixture"),
    ):
        with pytest.raises(RuntimeError):
            seed(schema_engine)
    with schema_engine.connect() as connection:
        for model in (Product, Retailer, DataSource, PriceObservation):
            assert connection.scalar(select(func.count()).select_from(model)) == 0
