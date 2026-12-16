from __future__ import annotations

from flask import Flask, jsonify, request

from inventory.data import find_item, inventory, next_id

app = Flask(__name__)


def validate_item(data: dict) -> str | None:
    """Validate incoming item fields. Return an error message or None if valid."""
    product_name = data.get("product_name")
    if not isinstance(product_name, str) or not product_name.strip():
        return "product_name is required and must not be blank"

    price = data.get("price")
    if isinstance(price, bool) or not isinstance(price, (int, float)) or price < 0:
        return "price is required and must be a number >= 0"

    stock = data.get("stock")
    if isinstance(stock, bool) or not isinstance(stock, int) or stock < 0:
        return "stock is required and must be a whole number >= 0"

    for field in ("barcode", "brands", "ingredients_text"):
        value = data.get(field)
        if value is not None and not isinstance(value, str):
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

    error = validate_item(data)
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


if __name__ == "__main__":
    app.run(port=5555, debug=True)