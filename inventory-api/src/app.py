from flask import Flask
from database import fetch_inventory, check_database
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
@app.route("/inventory")
def get_inventory():
    try:
       inventory = fetch_inventory()
       return inventory
    except psycopg.OperationalError:
        return {"error": "Service Unavailable"}, 503

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=True)