from __future__ import annotations

import pytest

from inventory.app import app
from inventory.data import reset_inventory


@pytest.fixture
def client():
    reset_inventory()
    app.config["TESTING"] = True
    return app.test_client()


def test_get_inventory(client):
    response = client.get("/inventory")
    data = response.get_json()

    assert response.status_code == 200
    assert isinstance(data, list)
    assert len(data) == 4


def test_get_inventory_item_found(client):
    response = client.get("/inventory/2")
    data = response.get_json()

    assert response.status_code == 200
    assert data["id"] == 2
    assert data["product_name"] == "Corn Flakes Breakfast Cereal"


def test_get_inventory_item_not_found(client):
    response = client.get("/inventory/99")
    data = response.get_json()

    assert response.status_code == 404
    assert data == {"error": "Item not found"}