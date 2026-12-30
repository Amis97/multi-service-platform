import psycopg
import os
import time
def create_order(items):
    if not items:
        raise ValueError("Order must contain at least one item")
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
                total_price = sum (
                item["quantity"] * item["unit_price"]
                for item in items
                )
                cur.execute("INSERT INTO orders(total_price) \
                VALUES(%s) RETURNING id",
                (total_price,)
                )
                order_id = cur.fetchone()[0]
                for item in items:
                    cur.execute(
                    """
                    INSERT INTO order_items
                    (order_id, product_id, quantity, unit_price)
                    VALUES (%s, %s, %s, %s)
                    """,
                (
                    order_id,
                    item["product_id"],
                    item["quantity"],
                    item["unit_price"]
                )
                    )
            return {
            "order_id": order_id,
            "total_price": total_price
            }

        except psycopg.OperationalError:
            if attempt == 2:
                print("Database connection error")
                raise
            time.sleep(2)

def fetch_order(order_id):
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
                cur.execute(
                    """
                    SELECT id, status, total_price, created_at 
                    FROM orders 
                    WHERE id = %s
                    """
                    ,(order_id,)
                    )                
                column = ["id", "status", "total_price", "created_at"]
                row = cur.fetchone()
                if row is None:
                    return None

                order = dict(zip(column, row))
                return order
        except psycopg.OperationalError:
            if attempt == 2:
                print("Database connection error")
                raise
            time.sleep(2)
def fetch_order_items(order_id):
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
                cur.execute(
                    """
                    SELECT id, order_id, product_id, quantity, unit_price 
                    FROM order_items 
                    WHERE order_id = %s 
                    ORDER BY id
                    """,
                    (order_id,)
                    )
                column = ["id", "order_id", "product_id", "quantity", "unit_price"]
                row = cur.fetchall()
                items = []
                for i in row:
                    item = dict(zip(column,i))
                    items.append(item)

            return items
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
    print(check_database())

