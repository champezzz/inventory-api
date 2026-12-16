from __future__ import annotations

from copy import deepcopy

INITIAL_INVENTORY = [
    {
        "id": 1,
        "barcode": "0041415009165",
        "product_name": "Organic Whole Milk",
        "brands": "Horizon Organic",
        "ingredients_text": "Organic Grade A Milk, Vitamin D3.",
        "price": 4.79,
        "stock": 20,
    },
    {
        "id": 2,
        "barcode": "0038000001277",
        "product_name": "Corn Flakes Breakfast Cereal",
        "brands": "Kellogg's",
        "ingredients_text": "Milled corn, sugar, malt flavor, contains 2% or less of salt.",
        "price": 3.99,
        "stock": 35,
    },
    {
        "id": 3,
        "barcode": "5449000000996",
        "product_name": "Coca-Cola Original Taste",
        "brands": "Coca-Cola",
        "ingredients_text": "Carbonated water, high fructose corn syrup, caramel color, phosphoric acid, natural flavors, caffeine.",
        "price": 1.50,
        "stock": 60,
    },
    {
        "id": 4,
        "barcode": "3017620422003",
        "product_name": "Nutella Hazelnut Spread",
        "brands": "Ferrero",
        "ingredients_text": "Sugar, palm oil, hazelnuts (13%), skimmed milk powder (8.7%), fat-reduced cocoa (7.4%), emulsifier: lecithins (soya), vanillin.",
        "price": 5.29,
        "stock": 18,
    },
]

inventory = deepcopy(INITIAL_INVENTORY)


def next_id() -> int:
    """Return the highest existing ID + 1 (or 1 if the list is empty)."""
    return max((item["id"] for item in inventory), default=0) + 1


def find_item(item_id: int) -> dict | None:
    """Return the matching inventory dictionary, or None if not found."""
    return next((item for item in inventory if item["id"] == item_id), None)


def reset_inventory() -> None:
    """Restore inventory to its initial state between tests."""
    inventory.clear()
    inventory.extend(deepcopy(INITIAL_INVENTORY))