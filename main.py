"""
main.py
Command-line interface for the Grocery Store Inventory Management System.
Run with: python main.py
"""

import db
import email_alert
from config import MIN_STOCK_LEVEL


def print_products(products):
    if not products:
        print("\nNo products found.\n")
        return
    print("\n{:<5}{:<20}{:<15}{:<15}{:<15}{:<14}{:<18}{:<10}".format(
        "ID", "Name", "Category", "Available Qty", "Sold Stock",
        "Last Change", "Balance (₹)", "Price"
    ))
    print("-" * 115)
    grand_total = 0
    for p in products:
        change     = p["last_change"]
        change_disp = f"+{change}" if change > 0 else str(change)
        balance    = float(p["quantity"]) * float(p["price"])
        grand_total += balance
        print("{:<5}{:<20}{:<15}{:<15}{:<15}{:<14}{:<18}{:<10}".format(
            p["product_id"], p["product_name"], p["category"] or "-",
            p["quantity"], p["sold_stock"], change_disp,
            f"{balance:,.2f}", float(p["price"])
        ))
    print("-" * 115)
    print(f"{'GRAND TOTAL INVENTORY VALUE':>93} ₹{grand_total:,.2f}")
    print(f"{'Global Minimum Stock Level (all products):':>93} {MIN_STOCK_LEVEL}\n")


def view_products_menu():
    products = db.view_products()
    print_products(products)


def add_product_menu():
    print("\n--- Add New Product ---")
    print(f"(Minimum stock level for all products is set to {MIN_STOCK_LEVEL} globally in config.py)")
    name     = input("Product Name: ").strip()
    category = input("Category: ").strip()
    try:
        quantity = int(input("Initial Quantity: ").strip())
        price    = float(input("Price (₹): ").strip())
    except ValueError:
        print("[ERROR] Quantity and price must be numbers.")
        return

    if db.add_product(name, category, quantity, price):
        print(f"[SUCCESS] '{name}' added with minimum stock = {MIN_STOCK_LEVEL}.")
    else:
        print("[FAILED] Could not add product.")


def update_stock_menu():
    print("\n--- Update Stock ---")
    view_products_menu()
    try:
        product_id = int(input("Enter Product ID to update: ").strip())
        print("Enter a positive number to RESTOCK, or a negative number to record a SALE.")
        change = int(input("Quantity change (e.g. 10 or -5): ").strip())
    except ValueError:
        print("[ERROR] Invalid input.")
        return

    if db.update_stock(product_id, change):
        print("[SUCCESS] Stock updated.")
        auto_check_low_stock(silent_if_none=True)
    else:
        print("[FAILED] Stock update failed.")


def delete_product_menu():
    print("\n--- Delete Product ---")
    view_products_menu()
    try:
        product_id = int(input("Enter Product ID to delete: ").strip())
    except ValueError:
        print("[ERROR] Invalid input.")
        return

    confirm = input(f"Are you sure you want to delete product {product_id}? (y/n): ").strip().lower()
    if confirm != "y":
        print("Cancelled.")
        return

    if db.delete_product(product_id):
        print("[SUCCESS] Product deleted.")
    else:
        print("[FAILED] Product not found or could not be deleted.")


def view_transactions_menu():
    print("\n--- Recent Stock Transactions (latest 20) ---")
    transactions = db.view_transactions(limit=20)
    if not transactions:
        print("No transactions recorded yet.\n")
        return
    print("{:<10}{:<20}{:<10}{:<10}{:<12}{:<12}{:<20}".format(
        "TxnID", "Product", "Type", "Change", "Prev Qty", "New Qty", "Date"
    ))
    print("-" * 95)
    for t in transactions:
        print("{:<10}{:<20}{:<10}{:<10}{:<12}{:<12}{:<20}".format(
            t["transaction_id"], t["product_name"], t["change_type"],
            t["change_amount"], t["previous_quantity"], t["new_quantity"],
            str(t["transaction_date"])
        ))
    print()


def category_summary_menu():
    print("\n--- Category-wise Stock Summary ---")
    summary = db.get_category_summary()
    if not summary:
        print("No data found.\n")
        return
    print("{:<20}{:<12}{:<18}{:<14}{:<18}".format(
        "Category", "Products", "Available Qty", "Sold Stock", "Total Value (₹)"
    ))
    print("-" * 82)
    grand_total = 0
    for row in summary:
        val = float(row["total_value"] or 0)
        grand_total += val
        print("{:<20}{:<12}{:<18}{:<14}{:<18}".format(
            row["category"] or "-", row["total_products"],
            row["total_available"], row["total_sold"],
            f"{val:,.2f}"
        ))
    print("-" * 82)
    print(f"{'GRAND TOTAL':>56} ₹{grand_total:,.2f}\n")


def auto_check_low_stock(silent_if_none=False):
    """
    Runs after every stock update.
    Sends ONE summary email for newly-low products (alert_sent = 0 only).
    """
    low_stock_items = db.get_low_stock_products()
    if not low_stock_items:
        if not silent_if_none:
            print("\nNo new low-stock alerts.\n")
        return

    print("\n--- Low Stock Detected ---")
    for product in low_stock_items:
        print(f"LOW STOCK: {product['product_name']} "
              f"(Qty: {product['quantity']}, Min: {product['minimum_stock']})")

    sent = email_alert.send_low_stock_summary_email(low_stock_items)
    if sent:
        for product in low_stock_items:
            db.mark_alert_sent(product["product_id"])
    print()


def manual_check_low_stock_and_alert():
    """
    Option 5 — always sends email for all currently low-stock products.
    """
    print("\n--- Checking Low Stock Levels ---")
    low_stock_items = db.get_all_low_stock_products()

    if not low_stock_items:
        print("All stock levels are healthy. No alerts needed.\n")
        return

    for product in low_stock_items:
        print(f"LOW STOCK: {product['product_name']} "
              f"(Qty: {product['quantity']}, Min: {product['minimum_stock']})")

    sent = email_alert.send_low_stock_summary_email(low_stock_items)
    if sent:
        for product in low_stock_items:
            db.mark_alert_sent(product["product_id"])
    print()


def main_menu():
    # Sync all products to the global minimum stock level on startup
    db.sync_global_min_stock()

    while True:
        print("=" * 45)
        print(" GROCERY STORE INVENTORY MANAGEMENT SYSTEM")
        print("=" * 45)
        print("1. View Products")
        print("2. Add New Product")
        print("3. Update Stock (Sale / Restock)")
        print("4. Delete Product")
        print("5. Check Low Stock & Send Alerts")
        print("6. View Transaction History")
        print("7. Category-wise Summary")
        print("8. Exit")
        choice = input("Enter your choice (1-8): ").strip()

        if choice == "1":
            view_products_menu()
        elif choice == "2":
            add_product_menu()
        elif choice == "3":
            update_stock_menu()
        elif choice == "4":
            delete_product_menu()
        elif choice == "5":
            manual_check_low_stock_and_alert()
        elif choice == "6":
            view_transactions_menu()
        elif choice == "7":
            category_summary_menu()
        elif choice == "8":
            print("Exiting... Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 8.")


if __name__ == "__main__":
    main_menu()
