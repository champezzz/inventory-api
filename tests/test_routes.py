from __future__ import annotations

from unittest.mock import patch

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


def test_create_inventory_item_valid(client):
    response = client.post(
        "/inventory",
        json={
            "barcode": "0013000006408",
            "product_name": "Tomato Ketchup",
            "brands": "Heinz",
            "ingredients_text": "Tomato concentrate, vinegar, sugar, salt.",
            "price": 3.49,
            "stock": 15,
        },
    )
    created = response.get_json()

    assert response.status_code == 201
    assert created["id"] == 5
    assert created["product_name"] == "Tomato Ketchup"

    all_response = client.get("/inventory")
    assert len(all_response.get_json()) == 5


def test_create_inventory_item_missing_product_name(client):
    response = client.post(
        "/inventory",
        json={"price": 2.99, "stock": 10},
    )

    assert response.status_code == 400
    assert "error" in response.get_json()


def test_create_inventory_item_negative_price(client):
    response = client.post(
        "/inventory",
        json={"product_name": "Orange Juice", "price": -1, "stock": 10},
    )

    assert response.status_code == 400
    assert "error" in response.get_json()


def test_create_inventory_item_text_price(client):
    response = client.post(
        "/inventory",
        json={"product_name": "Orange Juice", "price": "cheap", "stock": 10},
    )

    assert response.status_code == 400
    assert "error" in response.get_json()


def test_patch_inventory_item_price_only(client):
    response = client.patch("/inventory/1", json={"price": 2.5})
    updated = response.get_json()

    assert response.status_code == 200
    assert updated["price"] == 2.5
    assert updated["stock"] == 20

    verify_response = client.get("/inventory/1")
    assert verify_response.get_json()["price"] == 2.5


def test_patch_inventory_item_negative_stock(client):
    response = client.patch("/inventory/1", json={"stock": -5})

    assert response.status_code == 400
    assert "error" in response.get_json()


def test_patch_inventory_item_not_found(client):
    response = client.patch("/inventory/99", json={"price": 2.5})

    assert response.status_code == 404
    assert response.get_json() == {"error": "Item not found"}


def test_patch_inventory_item_empty_body(client):
    response = client.patch("/inventory/1", json={})

    assert response.status_code == 400
    assert response.get_json() == {"error": "No fields to update"}


def test_delete_inventory_item_found(client):
    response = client.delete("/inventory/1")
    data = response.get_json()

    assert response.status_code == 200
    assert data == {"message": "Item deleted"}

    assert client.get("/inventory/1").status_code == 404
    assert len(client.get("/inventory").get_json()) == 3


def test_delete_inventory_item_not_found(client):
    response = client.delete("/inventory/99")
    data = response.get_json()

    assert response.status_code == 404
    assert data == {"error": "Item not found"}


@patch("inventory.app.fetch_product_by_barcode")
def test_lookup_product_found(mock_fetch, client):
    mock_fetch.return_value = {"barcode": "123", "product_name": "Test Milk"}

    response = client.get("/products/lookup?barcode=123")
    data = response.get_json()

    assert response.status_code == 200
    assert data["product_name"] == "Test Milk"


@patch("inventory.app.fetch_product_by_barcode")
def test_lookup_product_not_found(mock_fetch, client):
    mock_fetch.return_value = None

    response = client.get("/products/lookup?barcode=123")
    data = response.get_json()

    assert response.status_code == 404
    assert data == {"error": "Product not found"}


def test_lookup_product_missing_barcode(client):
    response = client.get("/products/lookup")
    data = response.get_json()

    assert response.status_code == 400
    assert "error" in data