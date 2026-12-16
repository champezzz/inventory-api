from __future__ import annotations

from flask import Flask, jsonify

from inventory.data import find_item, inventory

app = Flask(__name__)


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


if __name__ == "__main__":
    app.run(port=5555, debug=True)