from flask import Flask, render_template
import requests

app = Flask(__name__)

@app.route("/")
def home():

    try:
        response = requests.get("http://product-api:5002/products", timeout=12)
        response.raise_for_status()
        products = response.json()
        response_inventory = requests.get("http://inventory-api:5002/inventory", timeout=12)
        response_inventory.raise_for_status()
        inventory = response_inventory.json()
        inventory_display = []
        for product in products:
            for inventory_item in inventory:
                if product["id"] == inventory_item["product_id"]:
                    inventory_display.append({
                    "product_name": product["name"], "product_id": inventory_item["product_id"],
                    "quantity": inventory_item["quantity"]
                     })
                    break
                    
        return render_template("index.html", products=products, inventory_display=inventory_display)
    except(requests.exceptions.ConnectionError, requests.exceptions.Timeout, requests.exceptions.HTTPError):
        print("Product API request failed")        
        return render_template("index.html", error="Products are temporarily unavailable"), 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
