from flask import Flask , request
import requests
from database import fetch_order, fetch_order_items, create_order, check_database
import psycopg
app = Flask(__name__)

@app.route("/health")
def health():
    return {"status": "ok"}
@app.route("/ready")
def readiness():
    try:
        check = check_database()
        return check
    except psycopg.OperationalError:
        return {"status": "not ready"}, 503 

@app.route("/test")
def testhttperror():
    return {"error": "Internal Server Error"}, 500
@app.route("/orders/<int:order_id>")
def get_order(order_id):
    try:
       order = fetch_order(order_id)
       if order is None:
            return {"error": "Order not found"}, 404
       items = fetch_order_items(order_id)
       return {
           
       "order": order, "items": items
       }
    except psycopg.OperationalError:
        return {"error": "Service Unavailable"}, 503
@app.route("/orders", methods=["POST"])
def set_order():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return {"error": "Invalid JSON data"}, 400

    items = data.get("items")

    if not isinstance(items, list) or not items:
        return {"error": "Invalid order items"}, 400

    for item in items:
        if not isinstance(item, dict):
            return {"error": "Invalid item"}, 400

        if type(item.get("product_id")) is not int or item["product_id"] <= 0:
            return {"error": "Invalid product ID"}, 400

        if type(item.get("quantity")) is not int or item["quantity"] <= 0:
            return {"error": "Invalid quantity"}, 400
    try:
        response = requests.get("http://product-api:5002/products", timeout=5)
        response.raise_for_status()
        products = response.json()
    except(requests.exceptions.RequestException):
        return {"error": "Product API unavailable"}, 503

    product_by_id = {product["id"]: product for product in products}

    validated_items = []

    for item in items:
        product = product_by_id.get(item["product_id"])

        if product is None:
            return {"error": "Product not found"}, 404

        validated_items.append({
            "product_id": item["product_id"],
            "quantity": item["quantity"],
            "unit_price": product["price"]
    })
    try:
        inventory_response = requests.get("http://inventory-api:5002/inventory", timeout=5)
        inventory_response.raise_for_status()
        inventory_items = inventory_response.json()
    except(requests.exceptions.RequestException):
        return {"error": "Inventory API unavailable"}, 503

    inventory_by_product_id = {
    item["product_id"]: item
    for item in inventory_items
}

    for item in validated_items:
        inventory = inventory_by_product_id.get(item["product_id"])

        available = inventory["quantity"] if inventory else 0

        if item["quantity"] > available:
            return {
            "error": "Insufficient inventory",
            "product_id": item["product_id"],
            "available": available
        }, 409

    try:
       result = create_order(validated_items)
       return result, 201
    except ValueError as e:
        return {"error": str(e)}, 400
    except psycopg.OperationalError:
        return {"error": "Service Unavailable"}, 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=True)