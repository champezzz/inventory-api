from __future__ import annotations

import requests

BASE_URL = "http://127.0.0.1:5555"
TIMEOUT = 10


def _extract_error(response: requests.Response) -> str:
    """Return the API error message from JSON, or a fallback status message."""
    try:
        data = response.json()
        if isinstance(data, dict) and "error" in data:
            return str(data["error"])
    except ValueError:
        pass
    return f"Request failed with status {response.status_code}"


def _format_item(item: dict) -> str:
    """Format an inventory dictionary for terminal output."""
    return (
        f"[{item['id']}] {item['product_name']} "
        f"({item.get('brands') or 'N/A'}) | "
        f"Barcode: {item.get('barcode') or 'N/A'} | "
        f"Price: ${item['price']:.2f} | Stock: {item['stock']}"
    )


def _parse_int(prompt: str) -> int | None:
    """Prompt for a non-negative integer; print a friendly message on bad input."""
    raw = input(prompt).strip()
    try:
        value = int(raw)
    except ValueError:
        print("Invalid input: please enter a whole number.")
        return None
    if value < 0:
        print("Invalid input: number cannot be negative.")
        return None
    return value


def _parse_float(prompt: str) -> float | None:
    """Prompt for a non-negative float; print a friendly message on bad input."""
    raw = input(prompt).strip()
    try:
        value = float(raw)
    except ValueError:
        print("Invalid input: please enter a valid number.")
        return None
    if value < 0:
        print("Invalid input: number cannot be negative.")
        return None
    return value


def view_inventory() -> None:
    """View all inventory items or look up a single item by ID."""
    mode = input("View (1) all items or (2) one by ID? ").strip()
    if mode == "1":
        try:
            response = requests.get(f"{BASE_URL}/inventory", timeout=TIMEOUT)
        except requests.ConnectionError:
            print("Is the API running?")
            return
        except requests.RequestException as exc:
            print(f"Request error: {exc}")
            return

        if response.status_code != 200:
            print(f"Error: {_extract_error(response)}")
            return

        items = response.json()
        if not items:
            print("Inventory is empty.")
            return
        for item in items:
            print(_format_item(item))

    elif mode == "2":
        item_id = _parse_int("Enter item ID: ")
        if item_id is None:
            return

        try:
            response = requests.get(f"{BASE_URL}/inventory/{item_id}", timeout=TIMEOUT)
        except requests.ConnectionError:
            print("Is the API running?")
            return
        except requests.RequestException as exc:
            print(f"Request error: {exc}")
            return

        if response.status_code != 200:
            print(f"Error: {_extract_error(response)}")
            return

        print(_format_item(response.json()))
    else:
        print("Invalid choice: please enter 1 or 2.")


def add_item() -> None:
    """Prompt for product details and POST a new item to the API."""
    product_name = input("Product name: ").strip()
    if not product_name:
        print("Invalid input: product name cannot be empty.")
        return

    brands = input("Brand (optional): ").strip()
    barcode = input("Barcode (optional): ").strip()
    price = _parse_float("Price: ")
    if price is None:
        return
    stock = _parse_int("Stock: ")
    if stock is None:
        return
    ingredients_text = input("Ingredients (optional): ").strip()

    payload = {
        "product_name": product_name,
        "brands": brands,
        "barcode": barcode,
        "price": price,
        "stock": stock,
        "ingredients_text": ingredients_text,
    }

    try:
        response = requests.post(f"{BASE_URL}/inventory", json=payload, timeout=TIMEOUT)
    except requests.ConnectionError:
        print("Is the API running?")
        return
    except requests.RequestException as exc:
        print(f"Request error: {exc}")
        return

    if response.status_code == 201:
        print("Added item:")
        print(_format_item(response.json()))
    else:
        print(f"Error: {_extract_error(response)}")


def update_item() -> None:
    """Prompt for an item ID and PATCH its price and/or stock."""
    item_id = _parse_int("Enter item ID to update: ")
    if item_id is None:
        return

    updates: dict[str, float | int] = {}

    price_raw = input("New price (leave blank to skip): ").strip()
    if price_raw:
        try:
            price = float(price_raw)
        except ValueError:
            print("Invalid input: price must be a number.")
            return
        if price < 0:
            print("Invalid input: price cannot be negative.")
            return
        updates["price"] = price

    stock_raw = input("New stock (leave blank to skip): ").strip()
    if stock_raw:
        try:
            stock = int(stock_raw)
        except ValueError:
            print("Invalid input: stock must be a whole number.")
            return
        if stock < 0:
            print("Invalid input: stock cannot be negative.")
            return
        updates["stock"] = stock

    if not updates:
        print("No fields to update.")
        return

    try:
        response = requests.patch(
            f"{BASE_URL}/inventory/{item_id}",
            json=updates,
            timeout=TIMEOUT,
        )
    except requests.ConnectionError:
        print("Is the API running?")
        return
    except requests.RequestException as exc:
        print(f"Request error: {exc}")
        return

    if response.status_code == 200:
        print("Updated item:")
        print(_format_item(response.json()))
    else:
        print(f"Error: {_extract_error(response)}")


def delete_item() -> None:
    """Prompt for an item ID and DELETE it from the API."""
    item_id = _parse_int("Enter item ID to delete: ")
    if item_id is None:
        return

    try:
        response = requests.delete(f"{BASE_URL}/inventory/{item_id}", timeout=TIMEOUT)
    except requests.ConnectionError:
        print("Is the API running?")
        return
    except requests.RequestException as exc:
        print(f"Request error: {exc}")
        return

    if response.status_code in (200, 204):
        print("Item deleted.")
    else:
        print(f"Error: {_extract_error(response)}")


def lookup_and_add_item() -> None:
    """Look up a barcode via /products/lookup, ask for price/stock, and POST to inventory."""
    barcode = input("Enter barcode to look up: ").strip()
    if not barcode:
        print("Invalid input: barcode cannot be empty.")
        return

    try:
        lookup_resp = requests.get(
            f"{BASE_URL}/products/lookup",
            params={"barcode": barcode},
            timeout=TIMEOUT,
        )
    except requests.ConnectionError:
        print("Is the API running?")
        return
    except requests.RequestException as exc:
        print(f"Request error: {exc}")
        return

    if lookup_resp.status_code != 200:
        print(f"Error: {_extract_error(lookup_resp)}")
        return

    product = lookup_resp.json()
    product_name = product.get("product_name") or barcode
    print(f"Found: {product_name} ({product.get('brands') or 'N/A'})")

    price = _parse_float("Price: ")
    if price is None:
        return
    stock = _parse_int("Stock: ")
    if stock is None:
        return

    payload = {
        "barcode": product.get("barcode") or barcode,
        "product_name": product_name,
        "brands": product.get("brands") or "",
        "ingredients_text": product.get("ingredients_text") or "",
        "price": price,
        "stock": stock,
    }

    try:
        create_resp = requests.post(
            f"{BASE_URL}/inventory",
            json=payload,
            timeout=TIMEOUT,
        )
    except requests.ConnectionError:
        print("Is the API running?")
        return
    except requests.RequestException as exc:
        print(f"Request error: {exc}")
        return

    if create_resp.status_code == 201:
        print("Added to inventory:")
        print(_format_item(create_resp.json()))
    else:
        print(f"Error: {_extract_error(create_resp)}")


def main() -> None:
    """Run the interactive inventory CLI menu."""
    while True:
        print("\n=== Shop Inventory Menu ===")
        print("1. View inventory (all or by ID)")
        print("2. Add a new item")
        print("3. Update item price or stock")
        print("4. Delete a product")
        print("5. Find product on OpenFoodFacts & add to inventory")
        print("6. Exit")

        choice = input("Choose an option (1-6): ").strip()
        if choice == "1":
            view_inventory()
        elif choice == "2":
            add_item()
        elif choice == "3":
            update_item()
        elif choice == "4":
            delete_item()
        elif choice == "5":
            lookup_and_add_item()
        elif choice == "6":
            print("Goodbye!")
            break
        else:
            print("Invalid option: please enter a number from 1 to 6.")


if __name__ == "__main__":
    main()