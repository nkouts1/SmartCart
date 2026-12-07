# SmartCart price data sources

Checked 2026-12-07. The application catalog uses the synthetic fixture. The real data below was collected for local analysis.

| Source | Access verified | Data and limits |
| --- | --- | --- |
| [Open Prices](https://github.com/openfoodfacts/open-prices/blob/main/docs/guides/data.md) | Public GET /api/v1/prices responded HTTP 200. The full pinned Parquet export was retrieved and analyzed. | ODbL. Real observations with date, location, price basis and barcode. 353,734 world rows. All 68 rows matching Greek location and EUR cover 67 distinct barcodes and 33 location IDs. |
| [Open Food Facts](https://openfoodfacts.github.io/documentation/docs/Product-Opener/v3/products/get-api-v3-product-code/) | Public GET /api/v3/product/{code} returned a product. | Barcode metadata, packaging and brands. The product database does not supply supermarket prices. |
| [e-Proionta price index](https://e-proionta.gr/deiktis-timon/dimosiografoi) | Published revision 7e5965d6e734 returned HTTP 200. | Aggregate index available with attribution. November 2026 monthly change +0.85%, with 106,897 matched listings. The separate index level was 101.56 with April 2026 = 100. Neither series is price history by SKU. |
| [ΠόσοΚάνει](https://www.primeminister.gr/2026/06/17/38741) | GET /products on api.posokanei.gov.gr returned HTTP 403 from this environment. No official external developer documentation was found. | Official launch describes roughly 10,000 products of broad consumption. A third party client reports /products, /products/{id}, /products/{id}/history, /meta/categories/tree, /meta/retailers and /meta/stats. |
| [e-Καταναλωτής](https://www.mindev.gov.gr/open-data/) | The old website returned HTTP 403 from this environment. The Ministry's 2024 inventory lists daily price data as open but does not specify a downloadable format or API. | Older projects depend on legacy Warply routes. Ask the authority for an official historical export and the current integration route. |
| [Data for Greece](https://dataforgreece.gr/dedomena/supermarket-prices/) | Published dashboard and a data request route. | Historical supermarket prices from 2021. Commercial use requires permission under its [published policy](https://dataforgreece.gr/attribution/). |

## GitHub projects

- [spyrosavl/posokanei](https://github.com/spyrosavl/posokanei) supplies a public research archive. Its latest manifest reports 10,334 catalog products on 2026-11-18 and its index lists 139 observed dates from 2026-06-22. The README documents missing products around 2026-07-31 to 2026-08-19 due to a 10,000-result cap and attributes primary data rights to the platform's holders.
- [orestislef/poso-kanei](https://github.com/orestislef/poso-kanei#api) documents the client endpoints and price history route.
- [komis1/e-katanalotis-data](https://github.com/komis1/e-katanalotis-data) publishes a product and category list from 2022 and a small price sample.
- [Eivalr/grocery-compare](https://github.com/Eivalr/grocery-compare) documents a legacy Warply implementation. These projects do not establish authorized current API access for SmartCart.

## What the real price history supports

The Greek Open Prices observations extend from 2024-07-05 to 2026-12-01. Three observations fall within the last 30 days of the check. For historical comparisons, group on the exact barcode, price basis and location. One group has two different observation days and its recorded price remained €15 on both. No barcode and price basis have observations at two locations on the same day. The data are too sparse for a broad retailer comparison or daily price history.

For a product price chart, store observation dates and prices per SKU, packaging, retailer and channel. Use the day's observed low only when at least one valid observation exists, show the number of sources and leave dates without data as gaps. Keep matched-listing changes distinct from changes caused by adding or removing stores from the comparison.

Reproduce from the repository root with Python 3.12:

```powershell
python scripts/check_price_sources.py
uv run --python 3.12 --with duckdb python scripts/profile_open_prices.py
```

The pinned Parquet export, Greek extract, coverage report, API checks and index revision are in ignored `.local/research/`.

## Request government data

Ask the published PosoKanei app support contact `support@posokanei.gov.gr` for the supported API or bulk feed and the appropriate owner. For a registered request, the Ministry of Development lists `protokollo@mnec.gr` on its [contact page](https://www.mindev.gov.gr/epikoinonia/). Request the current full Greek catalog, all available historical observations from both platforms, the coverage and field definitions, daily updates, access details and written reuse terms. The [official PosoKanei app listing](https://play.google.com/store/apps/details?id=gr.gov.posokanei&hl=en) lists support. Article 62 of Law 4727/2020 describes requests for further use directed to the public body that holds the data.
