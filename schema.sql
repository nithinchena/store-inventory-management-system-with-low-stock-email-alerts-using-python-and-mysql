-- ============================================================
-- Grocery Store Inventory Management System
-- Complete Database Schema - run this ONCE, from scratch
-- ============================================================

CREATE DATABASE IF NOT EXISTS grocery;
USE grocery;

-- Main products table
CREATE TABLE products (
    product_id     INT AUTO_INCREMENT PRIMARY KEY,
    product_name   VARCHAR(100) NOT NULL,
    category       VARCHAR(50),
    quantity       INT NOT NULL DEFAULT 0,        -- Available Qty
    sold_stock     INT NOT NULL DEFAULT 0,        -- Lifetime units sold
    last_change    INT NOT NULL DEFAULT 0,        -- Most recent change (+restock / -sale)
    minimum_stock  INT NOT NULL DEFAULT 0,        -- Threshold that triggers a low-stock email
    price          DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    alert_sent     TINYINT(1) NOT NULL DEFAULT 0, -- prevents duplicate low-stock emails
    created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Automation table: every stock change gets logged here automatically by the app
CREATE TABLE transactions (
    transaction_id    INT AUTO_INCREMENT PRIMARY KEY,
    product_id        INT NOT NULL,
    change_type       ENUM('SALE', 'RESTOCK') NOT NULL,
    change_amount     INT NOT NULL,               -- always stored as a positive number
    previous_quantity INT NOT NULL,
    new_quantity      INT NOT NULL,
    transaction_date  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

-- Sample starting data
INSERT INTO products (product_name, category, quantity, minimum_stock, price) VALUES
('Rice',          'Grains',      50, 15, 60.00),
('Sugar',         'Groceries',   30, 10, 45.00),
('Sunflower Oil', 'Cooking Oil', 20, 5,  150.00),
('Wheat Flour',   'Grains',      40, 10, 55.00),
('Salt',          'Groceries',   25, 5,  20.00);

-- Verify everything
SELECT * FROM products;
DESCRIBE products;
SELECT * FROM transactions;
