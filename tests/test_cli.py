from __future__ import annotations

from unittest.mock import Mock, patch

import requests

from inventory import cli


@patch("inventory.cli.requests.get")
@patch("builtins.input", side_effect=["2", "2"])
def test_view_one_item(mock_input, mock_get, capsys):
    mock_get.return_value = Mock(
        status_code=200,
        json=lambda: {
            "id": 2,
            "product_name": "Corn Flakes",
            "brands": "Kellogg's",
            "barcode": "",
            "price": 3.99,
            "stock": 35,
        },
    )

    cli.view_inventory()

    output = capsys.readouterr().out
    assert "Corn Flakes" in output


@patch("inventory.cli.requests.post")
@patch(
    "builtins.input",
    side_effect=["Oat Milk", "Oatly", "7394376616228", "3.99", "20", "Water, oats"],
)
def test_add_item(mock_input, mock_post, capsys):
    mock_post.return_value = Mock(
        status_code=201,
        json=lambda: {
            "id": 5,
            "product_name": "Oat Milk",
            "brands": "Oatly",
            "barcode": "7394376616228",
            "price": 3.99,
            "stock": 20,
        },
    )

    cli.add_item()

    output = capsys.readouterr().out
    assert "Added item" in output
    mock_post.assert_called_once()


@patch("inventory.cli.requests.patch")
@patch("builtins.input", side_effect=["1", "", "ten"])
def test_update_item_bad_stock(mock_input, mock_patch, capsys):
    cli.update_item()

    output = capsys.readouterr().out
    assert "whole number" in output
    mock_patch.assert_not_called()


@patch("inventory.cli.requests.delete")
@patch("builtins.input", side_effect=["99"])
def test_delete_missing_item(mock_input, mock_delete, capsys):
    mock_delete.return_value = Mock(
        status_code=404,
        json=lambda: {"error": "Item not found"},
    )

    cli.delete_item()

    output = capsys.readouterr().out
    assert "Item not found" in output


@patch("inventory.cli.requests.get", side_effect=requests.ConnectionError())
@patch("builtins.input", side_effect=["1"])
def test_server_down(mock_input, mock_get, capsys):
    cli.view_inventory()

    output = capsys.readouterr().out
    assert "Is the API running?" in output