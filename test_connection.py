"""
test_connection.py
Quick standalone check to confirm config.py + db.py can reach MySQL.
Run this BEFORE main.py.
"""

import db

print("Testing database connection...\n")
products = db.view_products()

if not products:
    print("Connected, but no products found (or connection failed - check error above).")
else:
    print(f"Success! Found {len(products)} products:\n")
    for p in products:
        print(p)
