"""Download the pinned Open Prices export and profile all Greek EUR rows."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

import duckdb

ROOT = Path(__file__).resolve().parents[1]
REVISION = "c900cbcc74429cf42d6817f254e2b421fc5891d9"
URL = f"https://huggingface.co/datasets/openfoodfacts/open-prices/resolve/{REVISION}/prices.parquet"
LICENSE = "https://github.com/openfoodfacts/open-prices/blob/main/docs/guides/data.md"


def rows(db, query):
    result = db.execute(query)
    return [
        dict(zip([col[0] for col in result.description], row))
        for row in result.fetchall()
    ]


def main():
    directory = ROOT / ".local" / "research" / "open-prices" / REVISION
    directory.mkdir(parents=True, exist_ok=True)
    full_export = directory / "prices.parquet"
    if not full_export.exists():
        unfinished = directory / "prices.parquet.part"
        request = Request(
            URL, headers={"User-Agent": "SmartCart/0.2 (Open Prices research)"}
        )
        with urlopen(request, timeout=60) as response, unfinished.open("wb") as target:
            for chunk in iter(lambda: response.read(1024 * 1024), b""):
                target.write(chunk)
        with duckdb.connect() as verify:
            verify.read_parquet(str(unfinished)).aggregate("count(*)").fetchall()[0]
        unfinished.replace(full_export)

    with full_export.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    with duckdb.connect() as db:
        db.read_parquet(str(full_export)).create_view("raw_prices")
        db.execute("""
            CREATE TEMP TABLE greek_prices AS
            SELECT id, type, product_code, COALESCE(product_product_name,product_name) AS product_name,
                   product_brands, product_quantity, category_tag, price, price_per, price_is_discounted,
                   price_without_discount, currency, date AS observed_date, location_id, location_type,
                   location_osm_name, location_osm_brand, location_osm_address_city, proof_type,
                   duplicate_of, source, created
            FROM raw_prices WHERE upper(location_osm_address_country_code) = 'GR' AND currency = 'EUR'
        """)
        db.execute("""
            CREATE VIEW comparable AS
            SELECT *, COALESCE(NULLIF(price_per,''), 'per package') AS basis
            FROM greek_prices
            WHERE type = 'PRODUCT' AND product_code IS NOT NULL AND product_code != ''
              AND price > 0 AND observed_date IS NOT NULL AND duplicate_of IS NULL
              AND location_id IS NOT NULL AND location_type = 'OSM'
              AND observed_date <= current_date
        """)
        db.execute("""
            CREATE VIEW series AS
            SELECT product_code, basis, location_id, observed_date,
                   MIN(price) AS daily_low, MAX(price) AS daily_high,
                   COUNT(*) AS observations, MAX(product_name) AS product_name,
                   MAX(product_quantity) AS product_quantity,
                   MAX(location_osm_name) AS store, MAX(location_osm_address_city) AS city
            FROM comparable GROUP BY product_code, basis, location_id, observed_date
        """)
        report = {
            "source": "Open Prices / Open Food Facts",
            "license": "ODbL",
            "license_url": LICENSE,
            "download_url": URL,
            "snapshot_revision": REVISION,
            "sha256": digest,
            "analyzed_at_utc": datetime.now(timezone.utc).isoformat(),
            "export_bytes": full_export.stat().st_size,
            "all_export_rows": db.execute("SELECT COUNT(*) FROM raw_prices").fetchone()[
                0
            ],
            "greece": rows(
                db,
                """
                SELECT COUNT(*) AS observations, COUNT(DISTINCT id) AS unique_ids,
                       COUNT(DISTINCT NULLIF(product_code,'')) AS barcodes,
                       COUNT(DISTINCT location_id) AS locations,
                       COUNT(DISTINCT NULLIF(location_osm_address_city,'')) AS cities,
                       COUNT(*) FILTER (WHERE product_code IS NULL OR product_code = '') AS without_barcode,
                       COUNT(*) FILTER (WHERE product_name IS NULL OR product_name = '') AS without_name,
                       COUNT(*) FILTER (WHERE price IS NULL OR price <= 0) AS invalid_price,
                       COUNT(*) FILTER (WHERE duplicate_of IS NOT NULL) AS marked_duplicates,
                       COUNT(*) FILTER (WHERE price IS NOT NULL AND price != ROUND(price,2)) AS subcent,
                       COUNT(*) FILTER (WHERE price_is_discounted) AS discounted,
                       COUNT(*) FILTER (WHERE observed_date > current_date) AS future_dated,
                       COUNT(*) FILTER (WHERE observed_date BETWEEN current_date - INTERVAL 30 DAY AND current_date) AS last_30_days,
                       COUNT(*) FILTER (WHERE observed_date BETWEEN current_date - INTERVAL 90 DAY AND current_date) AS last_90_days,
                       MIN(observed_date) AS first_date, MAX(observed_date) AS last_date
                FROM greek_prices
            """,
            )[0],
            "location_types": rows(
                db,
                "SELECT location_type, COUNT(*) AS observations FROM greek_prices GROUP BY 1 ORDER BY 2 DESC",
            ),
            "top_cities": rows(
                db,
                """
                SELECT location_osm_address_city AS city, COUNT(*) AS observations,
                       COUNT(DISTINCT location_id) AS locations
                FROM greek_prices WHERE NULLIF(location_osm_address_city,'') IS NOT NULL
                GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT 8
            """,
            ),
            "by_year": rows(
                db,
                "SELECT year(observed_date) AS year, COUNT(*) AS observations FROM greek_prices GROUP BY 1 ORDER BY 1",
            ),
            "comparable": rows(
                db,
                """
                SELECT COUNT(*) AS observations, COUNT(DISTINCT product_code) AS barcodes
                FROM comparable
            """,
            )[0],
            "history": rows(
                db,
                """
                WITH coverage AS (
                  SELECT product_code, basis, location_id, COUNT(*) AS dates,
                         COUNT(DISTINCT daily_low) AS distinct_daily_lows
                  FROM series GROUP BY 1,2,3
                )
                SELECT COUNT(*) AS series,
                       COUNT(*) FILTER (WHERE dates >= 2) AS series_with_two_dates,
                       COUNT(*) FILTER (WHERE dates >= 3) AS series_with_three_dates,
                       COUNT(*) FILTER (WHERE distinct_daily_lows >= 2) AS series_with_change,
                       COUNT(DISTINCT product_code) FILTER (WHERE dates >= 2) AS barcodes_with_two_dates,
                       COUNT(DISTINCT product_code) FILTER (WHERE distinct_daily_lows >= 2) AS barcodes_with_change
                FROM coverage
            """,
            )[0],
            "same_day_comparison": rows(
                db,
                """
                WITH daily AS (
                  SELECT product_code, basis, observed_date, COUNT(*) AS stores
                  FROM series GROUP BY 1,2,3 HAVING COUNT(*) >= 2
                )
                SELECT COUNT(*) AS comparable_product_days,
                       COUNT(DISTINCT product_code) AS barcodes,
                       MAX(observed_date) AS latest_comparison,
                       COUNT(*) FILTER (WHERE observed_date >= current_date - INTERVAL 90 DAY) AS product_days_in_last_90_days
                FROM daily
            """,
            )[0],
            "example_series": rows(
                db,
                """
                WITH ranked AS (
                  SELECT product_code,basis,location_id,COUNT(*) AS dates,MAX(observed_date) AS latest
                  FROM series GROUP BY 1,2,3
                  HAVING COUNT(*) >= 2
                     AND COUNT(product_name) > 0 AND COUNT(store) > 0
                  ORDER BY dates DESC, latest DESC, product_code, basis, location_id LIMIT 1
                )
                SELECT s.* FROM series AS s JOIN ranked USING (product_code,basis,location_id)
                ORDER BY observed_date
            """,
            ),
        }
        extract = directory / "greece-eur.parquet"
        db.table("greek_prices").write_parquet(str(extract))
        assert (
            db.read_parquet(str(extract)).aggregate("count(*)").fetchall()[0][0]
            == report["greece"]["observations"]
        )

    (directory / "coverage.json").write_text(
        json.dumps(report, ensure_ascii=False, default=str, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        json.dumps(
            {
                **report,
                "example_series": report["example_series"][:20],
                "directory": str(directory),
            },
            ensure_ascii=True,
            default=str,
        )
    )


if __name__ == "__main__":
    main()
