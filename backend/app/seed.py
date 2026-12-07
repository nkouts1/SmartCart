"""Explicit local-only synthetic fixture import; never fetches real prices."""

import json
from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import func, select, text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.database import get_engine
from app.models import DataSource, PriceObservation, Product, Retailer
from app.search import normalize_search

BASE_PRODUCTS = [
    ("Γάλα πλήρες", "Γαλακτοκομικά", "L", "1"),
    ("Γιαούρτι στραγγιστό", "Γαλακτοκομικά", "g", "200"),
    ("Τυρί φέτα", "Γαλακτοκομικά", "g", "200"),
    ("Βούτυρο", "Γαλακτοκομικά", "g", "100"),
    ("Ρύζι καρολίνα", "Τρόφιμα", "g", "250"),
    ("Μακαρόνια σπαγγέτι", "Τρόφιμα", "g", "250"),
    ("Φακές ψιλές", "Τρόφιμα", "g", "250"),
    ("Αλεύρι για όλες τις χρήσεις", "Τρόφιμα", "g", "500"),
    ("Μήλα κόκκινα", "Φρούτα και λαχανικά", "kg", "0.5"),
    ("Μπανάνες", "Φρούτα και λαχανικά", "kg", "0.5"),
    ("Ντομάτες", "Φρούτα και λαχανικά", "kg", "0.5"),
    ("Πατάτες", "Φρούτα και λαχανικά", "kg", "1"),
    ("Χυμός πορτοκάλι", "Ροφήματα", "L", "0.25"),
    ("Νερό εμφιαλωμένο", "Ροφήματα", "L", "0.5"),
    ("Καφές ελληνικός", "Ροφήματα", "g", "100"),
    ("Τσάι βουνού", "Ροφήματα", "g", "50"),
    ("Απορρυπαντικό ρούχων", "Είδη σπιτιού", "L", "0.5"),
    ("Υγρό πιάτων", "Είδη σπιτιού", "mL", "250"),
    ("Χαρτί κουζίνας", "Είδη σπιτιού", "τεμ.", "2"),
    ("Σακούλες απορριμμάτων", "Είδη σπιτιού", "τεμ.", "10"),
]


def seed(engine=None) -> dict[str, int]:
    engine = engine or get_engine()
    with Session(engine) as session, session.begin():
        session.execute(text("SELECT pg_advisory_xact_lock(73981021)"))
        session.execute(
            insert(DataSource)
            .values(
                code="synthetic-v1",
                name="SmartCart synthetic fixture v1",
                data_kind="synthetic",
                license="Generated demo data; no real market observations",
            )
            .on_conflict_do_nothing(index_elements=["code"])
        )
        source_id = session.scalar(
            select(DataSource.id).where(DataSource.code == "synthetic-v1")
        )
        retailers = []
        for code, name in [
            ("demo-a", "Δείγμα Αγορά Α"),
            ("demo-b", "Δείγμα Αγορά Β"),
            ("demo-c", "Δείγμα Αγορά Γ"),
        ]:
            session.execute(
                insert(Retailer)
                .values(code=code, name=name)
                .on_conflict_do_nothing(index_elements=["code"])
            )
            retailers.append(
                session.scalar(select(Retailer.id).where(Retailer.code == code))
            )
        generated_at = datetime.now(UTC)
        for base_index, (name, category, unit, base_size) in enumerate(BASE_PRODUCTS):
            for size in range(1, 6):
                index = base_index * 5 + size - 1
                sku = f"SYNTH-{index + 1:04d}"
                quantity = Decimal(base_size) * size
                brand = "Demo Foods" if base_index < 16 else "Demo Home"
                session.execute(
                    insert(Product)
                    .values(
                        sku=sku,
                        name=name,
                        brand=brand,
                        category=category,
                        quantity=quantity,
                        unit=unit,
                        search_text=normalize_search(
                            f"{name} {brand} {quantity} {unit}"
                        ),
                    )
                    .on_conflict_do_update(
                        index_elements=["sku"],
                        set_={
                            "search_text": normalize_search(
                                f"{name} {brand} {quantity} {unit}"
                            )
                        },
                    )
                )
                product_id = session.scalar(
                    select(Product.id).where(Product.sku == sku)
                )
                for retailer_index, retailer_id in enumerate(retailers):
                    if index == 99 or (index % 7 == 0 and retailer_index == 2):
                        continue
                    cents = (
                        80 + (base_index * 37 + size * 29 + retailer_index * 47) % 700
                    )
                    session.execute(
                        insert(PriceObservation)
                        .values(
                            product_id=product_id,
                            retailer_id=retailer_id,
                            source_id=source_id,
                            external_id=f"{sku}:demo-{retailer_index}:v1",
                            price_cents=cents,
                            observed_at=generated_at,
                            sales_channel="physical_store",
                        )
                        .on_conflict_do_nothing(
                            constraint="uq_source_external_observation"
                        )
                    )
        counts = {
            table.__tablename__: session.scalar(select(func.count()).select_from(table))
            for table in (Product, Retailer, PriceObservation)
        }
    return counts


if __name__ == "__main__":
    print(json.dumps(seed(), sort_keys=True))
