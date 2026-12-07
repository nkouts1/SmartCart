"""Check read-only price and product feeds and save the published price index."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from decimal import Decimal
import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / ".local" / "research"
AGENT = "SmartCart/0.2 (https://github.com/nkouts1/SmartCart)"
ENDPOINTS = {
    "open_prices": "https://prices.openfoodfacts.org/api/v1/prices?location__osm_address_country_code=gr&currency=EUR&size=1",
    "open_food_facts": "https://world.openfoodfacts.org/api/v3/product/3017620422003?fields=code,product_name,brands,quantity",
    "e_proionta_index": "https://e-proionta.gr/api/v1/insights/price-index/revisions/7e5965d6e734",
    "posokanei_products": "https://api.posokanei.gov.gr/products?countries=all&page_size=1",
    "legacy_e_katanalotis_site": "https://e-katanalotis.gov.gr/",
}


def probe(item):
    key, url = item
    result = {"source": key, "host": urlparse(url).hostname}
    request = Request(
        url,
        headers={"User-Agent": AGENT, "Accept": "application/json, text/html;q=0.5"},
    )
    try:
        with urlopen(request, timeout=16) as response:
            result["status"] = response.status
            result["final_host"] = urlparse(response.url).hostname
            result["content_type"] = response.headers.get_content_type()
            if "json" not in result["content_type"]:
                return result
            data = response.read(2 * 1024 * 1024 + 1)
        if len(data) > 2 * 1024 * 1024:
            result["note"] = "Response exceeds probe size limit"
            return result
        payload = json.loads(data, parse_float=Decimal)
        if isinstance(payload, dict):
            result["fields"] = sorted(payload)
            if isinstance(payload.get("total"), int):
                result["total"] = payload["total"]
            if key == "open_food_facts":
                result["product_found"] = bool(payload.get("product"))
        if key == "e_proionta_index" and isinstance(payload, dict):
            (OUT / "e-proionta-index-7e5965d6e734.json").write_bytes(data)
            result["saved"] = "e-proionta-index-7e5965d6e734.json"
    except HTTPError as error:
        result["status"] = error.code
    except (URLError, TimeoutError, ValueError) as error:
        result["error"] = str(error)
    return result


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=5) as pool:
        checks = list(pool.map(probe, ENDPOINTS.items()))
    report = {"checked_at": datetime.now(timezone.utc).isoformat(), "checks": checks}
    (OUT / "api-checks.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report))


if __name__ == "__main__":
    main()
