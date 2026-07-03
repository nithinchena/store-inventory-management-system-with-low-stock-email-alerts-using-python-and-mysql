"""
config.py
Database and email credentials.
"""

# ---------- MySQL Database Settings ----------
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "msmn@2006",
    "database": "grocery"
}

# ---------- Global Minimum Stock Level ----------
# This single value applies to ALL products.
# Change this number to update the alert threshold for every product at once.
MIN_STOCK_LEVEL = 10

# ---------- Email (Gmail) Settings ----------
EMAIL_SENDER = "nithinchena@gmail.com"
EMAIL_PASSWORD = "nzdq wjss skxu trql"
EMAIL_RECEIVER = "nithinchena@gmail.com"

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
