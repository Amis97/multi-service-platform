import psycopg
import os
import time
def fetch_inventory():
    for attempt in range(3):
        try:
            with psycopg.connect(
                host=os.getenv("DATABASE_HOST"),
                port=os.getenv("DATABASE_PORT"),
                user=os.getenv("DATABASE_USER"),
                password=os.getenv("DATABASE_PASSWORD"),
                dbname = os.getenv("DATABASE_NAME"),
                connect_timeout=2 
                ) as conn:
           
                #print(conn.info.dbname)
                cur = conn.cursor()
                cur.execute("SELECT id, product_id, quantity FROM test_inventory")
                column = ["id", "product_id", "quantity"]
                row = cur.fetchall()
                inventory_items = []
                for i in row:
                    inventory = dict(zip(column, i))
                    inventory_items.append(inventory)

                #conn.close()

            return inventory_items
        except psycopg.OperationalError:
            if attempt == 2:
                print("Database connection error")
                raise
            time.sleep(2)

def check_database():
        try:
            with psycopg.connect(
                host=os.getenv("DATABASE_HOST"),
                port=os.getenv("DATABASE_PORT"),
                user=os.getenv("DATABASE_USER"),
                password=os.getenv("DATABASE_PASSWORD"),
                dbname = os.getenv("DATABASE_NAME"),
                connect_timeout=2 
                ) as conn:
               
                cur = conn.cursor()
                cur.execute("SELECT 1")
            return {"status": "ready"}
        except psycopg.OperationalError:
                print("Database connection error")
                raise

if __name__== "__main__":
    print(fetch_inventory())

