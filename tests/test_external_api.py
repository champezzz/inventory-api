from __future__ import annotations

from unittest.mock import Mock, patch

import pytest
import requests

from inventory.external_api import (
    ExternalAPIError,
    fetch_product_by_barcode,
    search_products_by_name,
)


@patch("inventory.external_api.requests.get")
def test_fetch_product_found(mock_get):
    mock_get.return_value = Mock(
        status_code=200,
        json=lambda: {
            "status": 1,
            "product": {"code": "123", "product_name": "Test Milk"},
        },
    )

    result = fetch_product_by_barcode("123")

    assert result is not None
    assert result["barcode"] == "123"
    assert result["product_name"] == "Test Milk"


@patch("inventory.external_api.requests.get")
def test_fetch_product_not_found_status_zero(mock_get):
    mock_get.return_value = Mock(
        status_code=200,
        json=lambda: {"status": 0},
    )

    result = fetch_product_by_barcode("999")

    assert result is None


@patch("inventory.external_api.requests.get")
def test_fetch_product_not_found_http_404(mock_get):
    mock_get.return_value = Mock(status_code=404)

    result = fetch_product_by_barcode("0000000000000")

    assert result is None


@patch("inventory.external_api.requests.get")
def test_fetch_product_timeout(mock_get):
    mock_get.side_effect = requests.Timeout()

    with pytest.raises(ExternalAPIError):
        fetch_product_by_barcode("123")


@patch("inventory.external_api.requests.get")
def test_fetch_product_server_error(mock_get):
    mock_get.return_value = Mock(status_code=500)

    with pytest.raises(ExternalAPIError):
        fetch_product_by_barcode("123")


@patch("inventory.external_api.requests.get")
def test_search_products_by_name_returns_two(mock_get):
    mock_get.return_value = Mock(
        status_code=200,
        json=lambda: {
            "products": [
                {"code": "111", "product_name": "Oat Milk", "brands": "Oatly"},
                {"code": "222", "product_name": "Soy Milk", "brands": "Alpro"},
            ]
        },
    )

    result = search_products_by_name("Milk")

    assert len(result) == 2
    assert result[0]["product_name"] == "Oat Milk"
    assert result[1]["product_name"] == "Soy Milk"


@patch("inventory.external_api.requests.get")
def test_search_products_by_name_empty(mock_get):
    mock_get.return_value = Mock(
        status_code=200,
        json=lambda: {"products": []},
    )

    result = search_products_by_name("UnknownProductXYZ")

    assert result == []