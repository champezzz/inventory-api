from flask import Flask, jsonify

app = Flask(__name__)


@app.get("/")
def index():
    return jsonify({
        "name": "Shop Inventory Management API",
        "status": "running",
    }), 200


if __name__ == "__main__":
    app.run(port=5555, debug=True)