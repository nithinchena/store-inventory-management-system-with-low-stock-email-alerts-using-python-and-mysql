"""
db.py
All database (MySQL) interaction logic lives here.
"""

import mysql.connector
from mysql.connector import Error
from config import DB_CONFIG, MIN_STOCK_LEVEL


def get_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"[ERROR] Could not connect to database: {e}")
        return None


def sync_global_min_stock():
    """
    Updates every product's minimum_stock to match the global MIN_STOCK_LEVEL
    from config.py. Called once at app startup so the constant stays in sync.
    """
    conn = get_connection()
    if not conn:
        return
    try:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE products SET minimum_stock = %s", (MIN_STOCK_LEVEL,)
        )
        conn.commit()
    finally:
        cursor.close()
        conn.close()


def view_products():
    conn = get_connection()
    if not conn:
        return []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM products ORDER BY product_id")
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


def add_product(name, category, quantity, price):
    """Insert a new product using the global MIN_STOCK_LEVEL as minimum_stock."""
    conn = get_connection()
    if not conn:
        return False
    try:
        cursor = conn.cursor()
        query = """
            INSERT INTO products (product_name, category, quantity, minimum_stock, price)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(query, (name, category, quantity, MIN_STOCK_LEVEL, price))
        conn.commit()
        return True
    except Error as e:
        print(f"[ERROR] Could not add product: {e}")
        return False
    finally:
        cursor.close()
        conn.close()


def update_stock(product_id, change_amount):
    conn = get_connection()
    if not conn:
        return False
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT quantity, minimum_stock, sold_stock FROM products WHERE product_id = %s",
            (product_id,)
        )
        product = cursor.fetchone()
        if not product:
            print("[ERROR] Product not found.")
            return False

        previous_quantity = product["quantity"]
        new_quantity = previous_quantity + change_amount
        if new_quantity < 0:
            print("[ERROR] Stock cannot go negative. Operation cancelled.")
            return False

        is_sale = change_amount < 0
        new_sold_stock = product["sold_stock"] + abs(change_amount) if is_sale else product["sold_stock"]

        if new_quantity > product["minimum_stock"]:
            cursor.execute(
                """UPDATE products
                   SET quantity = %s, sold_stock = %s, last_change = %s, alert_sent = 0
                   WHERE product_id = %s""",
                (new_quantity, new_sold_stock, change_amount, product_id)
            )
        else:
            cursor.execute(
                """UPDATE products
                   SET quantity = %s, sold_stock = %s, last_change = %s
                   WHERE product_id = %s""",
                (new_quantity, new_sold_stock, change_amount, product_id)
            )

        change_type = "SALE" if is_sale else "RESTOCK"
        cursor.execute(
            """INSERT INTO transactions
               (product_id, change_type, change_amount, previous_quantity, new_quantity)
               VALUES (%s, %s, %s, %s, %s)""",
            (product_id, change_type, abs(change_amount), previous_quantity, new_quantity)
        )
        conn.commit()
        return True
    except Error as e:
        print(f"[ERROR] Could not update stock: {e}")
        return False
    finally:
        cursor.close()
        conn.close()


def delete_product(product_id):
    conn = get_connection()
    if not conn:
        return False
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM products WHERE product_id = %s", (product_id,))
        conn.commit()
        return cursor.rowcount > 0
    except Error as e:
        print(f"[ERROR] Could not delete product: {e}")
        return False
    finally:
        cursor.close()
        conn.close()


def get_low_stock_products():
    """Auto-check: only returns products not yet alerted this dip."""
    conn = get_connection()
    if not conn:
        return []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM products WHERE quantity <= minimum_stock AND alert_sent = 0"
        )
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


def get_all_low_stock_products():
    """Manual check: returns ALL low-stock products regardless of alert_sent."""
    conn = get_connection()
    if not conn:
        return []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM products WHERE quantity <= minimum_stock"
        )
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


def mark_alert_sent(product_id):
    conn = get_connection()
    if not conn:
        return False
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE products SET alert_sent = 1 WHERE product_id = %s", (product_id,))
        conn.commit()
        return True
    finally:
        cursor.close()
        conn.close()


def view_transactions(limit=20):
    conn = get_connection()
    if not conn:
        return []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """SELECT t.transaction_id, p.product_name, t.change_type, t.change_amount,
                      t.previous_quantity, t.new_quantity, t.transaction_date
               FROM transactions t
               JOIN products p ON t.product_id = p.product_id
               ORDER BY t.transaction_date DESC
               LIMIT %s""",
            (limit,)
        )
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


def get_category_summary():
    """Returns total available qty, total sold stock, and total balance value per category."""
    conn = get_connection()
    if not conn:
        return []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """SELECT category,
                      COUNT(*) AS total_products,
                      SUM(quantity) AS total_available,
                      SUM(sold_stock) AS total_sold,
                      SUM(quantity * price) AS total_value
               FROM products
               GROUP BY category
               ORDER BY category"""
        )
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()
