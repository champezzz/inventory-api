from __future__ import annotations

from flask import Flask, jsonify, request

from inventory.data import find_item, inventory, next_id
from inventory.external_api import ExternalAPIError, fetch_product_by_barcode

app = Flask(__name__)

ALLOWED_FIELDS = (
    "barcode",
    "product_name",
    "brands",
    "ingredients_text",
    "price",
    "stock",
)


def check_number(data: dict, field: str, whole: bool = False) -> str | None:
    """Validate that field in data is a non-negative int (if whole) or number."""
    value = data.get(field)
    expected_type = int if whole else (int, float)
    if isinstance(value, bool) or not isinstance(value, expected_type) or value < 0:
        kind = "whole number" if whole else "number"
        return f"{field} must be a {kind} >= 0"
    return None


def validate_item(data: dict, partial: bool = False) -> str | None:
    """Validate incoming item fields. Return an error message or None if valid."""
    if partial and not any(field in data for field in ALLOWED_FIELDS):
        return "No fields to update"

    if not partial or "product_name" in data:
        product_name = data.get("product_name")
        if not isinstance(product_name, str) or not product_name.strip():
            return "product_name must be a non-empty string"

    if not partial or "price" in data:
        error = check_number(data, "price")
        if error:
            return error

    if not partial or "stock" in data:
        error = check_number(data, "stock", whole=True)
        if error:
            return error

    for field in ("barcode", "brands", "ingredients_text"):
        if field in data and data[field] is not None and not isinstance(data[field], str):
            return f"{field} must be a string"

    return None


@app.get("/")
def index():
    return jsonify({
        "name": "Shop Inventory Management API",
        "status": "running",
    }), 200


@app.get("/inventory")
def get_inventory():
    return jsonify(inventory), 200


@app.get("/inventory/<int:item_id>")
def get_inventory_item(item_id: int):
    item = find_item(item_id)
    if item is None:
        return jsonify({"error": "Item not found"}), 404
    return jsonify(item), 200


@app.post("/inventory")
def create_inventory_item():
    data = request.get_json(silent=True) or {}
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    error = validate_item(data, partial=False)
    if error is not None:
        return jsonify({"error": error}), 400

    new_item = {
        "id": next_id(),
        "barcode": (data.get("barcode") or "").strip(),
        "product_name": data["product_name"].strip(),
        "brands": (data.get("brands") or "").strip(),
        "ingredients_text": (data.get("ingredients_text") or "").strip(),
        "price": float(data["price"]),
        "stock": data["stock"],
    }
    inventory.append(new_item)
    return jsonify(new_item), 201


@app.patch("/inventory/<int:item_id>")
def update_inventory_item(item_id: int):
    item = find_item(item_id)
    if item is None:
        return jsonify({"error": "Item not found"}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    error = validate_item(data, partial=True)
    if error is not None:
        return jsonify({"error": error}), 400

    for field in ALLOWED_FIELDS:
        if field in data:
            if field == "price":
                item[field] = float(data[field])
            elif field == "stock":
                item[field] = data[field]
            else:
                item[field] = (data[field] or "").strip()

    return jsonify(item), 200


@app.delete("/inventory/<int:item_id>")
def delete_inventory_item(item_id: int):
    item = find_item(item_id)
    if item is None:
        return jsonify({"error": "Item not found"}), 404

    inventory.remove(item)
    return jsonify({"message": "Item deleted"}), 200


@app.get("/products/lookup")
def lookup_product():
    barcode = (request.args.get("barcode") or "").strip()
    if not barcode:
        return jsonify({"error": "barcode query parameter is required"}), 400

    try:
        product = fetch_product_by_barcode(barcode)
    except ExternalAPIError:
        return jsonify({"error": "OpenFoodFacts is unavailable"}), 503

    if product is None:
        return jsonify({"error": "Product not found"}), 404

    return jsonify(product), 200


if __name__ == "__main__":
    app.run(port=5555, debug=True)