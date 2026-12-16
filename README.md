# Shop Inventory Management System

A Python and Flask application for managing a shop's inventory. It includes a REST API, an OpenFoodFacts integration for barcode lookups, and an interactive command-line interface.

## Features

- View, add, update, and delete inventory items.
- Look up product details using a barcode through OpenFoodFacts.
- Add products found through barcode searches to the inventory.
- Validate incoming product data.
- Run automated tests using pytest.

## Project Components

1. **REST API** (`inventory/app.py`) – Handles inventory operations using Flask.
2. **Inventory Data** (`inventory/data.py`) – Stores inventory items in an in-memory list.
3. **External API** (`inventory/external_api.py`) – Fetches product information from OpenFoodFacts using `requests`.
4. **CLI** (`inventory/cli.py`) – Provides a menu for interacting with the API.

## Installation

Clone the repository and navigate to the project directory:

```bash
git clone https://github.com/champezzz/inventory-api.git
cd inventory-api
```

Install the dependencies:

```bash
pipenv install --dev
pipenv shell
```

## Running the Application

Open two terminals in the project directory.

**Terminal 1 – Start the API:**

```bash
python -m inventory.app
```

The API runs on port `5555`.

**Terminal 2 – Start the CLI:**

```bash
python -m inventory.cli
```

## API Endpoints

Base URL: `http://127.0.0.1:5555`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Check API status. |
| GET | `/inventory` | Get all inventory items. |
| GET | `/inventory/<id>` | Get an item by ID. |
| POST | `/inventory` | Add a new inventory item. |
| PATCH | `/inventory/<id>` | Update an item's details. |
| DELETE | `/inventory/<id>` | Delete an inventory item. |
| GET | `/products/lookup?barcode=<barcode>` | Look up a product using its barcode. |

Errors return JSON responses with an `error` message. Common status codes include **400** (invalid input), **404** (item or product not found), and **503** (OpenFoodFacts unavailable).

### Example: Add an Inventory Item

**Request:**

```http
POST /inventory
Content-Type: application/json
```

```json
{
  "barcode": "0013000006408",
  "product_name": "Tomato Ketchup",
  "brands": "Heinz",
  "ingredients_text": "Tomato concentrate, vinegar, sugar, salt.",
  "price": 3.49,
  "stock": 15
}
```

**Response (201 Created):**

```json
{
  "id": 5,
  "barcode": "0013000006408",
  "product_name": "Tomato Ketchup",
  "brands": "Heinz",
  "ingredients_text": "Tomato concentrate, vinegar, sugar, salt.",
  "price": 3.49,
  "stock": 15
}
```

## CLI Usage

The CLI provides the following options:

```text
=== Shop Inventory Menu ===
1. View inventory (all or by ID)
2. Add a new item
3. Update item price or stock
4. Delete a product
5. Find product on OpenFoodFacts & add to inventory
6. Exit
```

Example barcode lookup:

```text
Choose an option (1-6): 5
Enter barcode to look up: 3017620422003

Found: Nutella (Ferrero, Nutella)
Price: 5.49
Stock: 15

Added to inventory:
[5] Nutella (Ferrero, Nutella) | Barcode: 3017620422003 | Price: $5.49 | Stock: 15
```

## Running Tests

Run the test suite with:

```bash
pytest -v
```

The tests use `unittest.mock` to simulate external API requests, so they do not require a live connection to OpenFoodFacts.

## Author

**Osteen Murimi** – [GitHub](https://github.com/champezzz)

## License

MIT License