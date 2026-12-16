from __future__ import annotations

import requests

BASE_URL = "https://world.openfoodfacts.org"
HEADERS = {
    "User-Agent": "InventoryAPI/1.0 (https://github.com/champezzz/inventory-api)",
}
TIMEOUT = 10


class ExternalAPIError(Exception):
    """Raised when OpenFoodFacts is unreachable or returns an invalid response."""

    pass


def _get_json(
    url: str,
    params: dict | None = None,
    allow_404: bool = False,
) -> dict | None:
    """Perform a GET request to OpenFoodFacts and return parsed JSON."""
    try:
        response = requests.get(url, params=params, headers=HEADERS, timeout=TIMEOUT)
    except requests.RequestException as exc:
        raise ExternalAPIError(f"OpenFoodFacts request failed: {exc}") from exc

    if allow_404 and response.status_code == 404:
        return None

    if response.status_code != 200:
        raise ExternalAPIError(
            f"OpenFoodFacts returned status {response.status_code}"
        )

    try:
        return response.json()
    except ValueError as exc:
        raise ExternalAPIError("Invalid JSON response from OpenFoodFacts") from exc


def to_inventory_fields(product: dict) -> dict:
    """Extract and normalize OpenFoodFacts fields into our inventory schema."""
    return {
        "barcode": str(product.get("code") or "").strip(),
        "product_name": (product.get("product_name") or "").strip(),
        "brands": (product.get("brands") or "").strip(),
        "ingredients_text": (product.get("ingredients_text") or "").strip(),
    }


def fetch_product_by_barcode(barcode: str) -> dict | None:
    """Look up a single product on OpenFoodFacts by barcode."""
    clean_barcode = str(barcode).strip()
    url = f"{BASE_URL}/api/v2/product/{clean_barcode}.json"

    data = _get_json(url, allow_404=True)
    if data is None or data.get("status") != 1 or not isinstance(data.get("product"), dict):
        return None

    item = to_inventory_fields(data["product"])
    if not item["barcode"]:
        item["barcode"] = clean_barcode
    return item


def search_products_by_name(name: str, limit: int = 5) -> list[dict]:
    """Search OpenFoodFacts products by name and return a list of converted items."""
    params = {
        "search_terms": name,
        "search_simple": 1,
        "json": 1,
        "page_size": limit,
    }

    data = _get_json(f"{BASE_URL}/cgi/search.pl", params=params)
    if not data or not isinstance(data.get("products"), list):
        return []

    return [
        to_inventory_fields(product)
        for product in data["products"]
        if isinstance(product, dict)
    ]