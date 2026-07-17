# Technical Specification & Architecture Report: Inventory Management System

This document details the database schema, system architecture, API endpoints, and user interface panels for the SQL-based **Inventory Management System**.

---

## 1. Executive Summary

The Inventory Management System is an interactive Single Page Application (SPA) designed to manage products and track inventory transactions. It interfaces with a XAMPP MariaDB/MySQL database running on port `3307` via a Flask backend, managing stock levels (IN/OUT adjustments) and displaying real-time alerts in a custom dark-mode teal-neon glassmorphic interface.

---

## 2. Technology Stack

The components used to build the application are:

| Layer | Component | Version / Standard | Purpose |
| :--- | :--- | :--- | :--- |
| **Backend & Routing** | Flask | `3.0.3` | Serves static assets, routes layout templates, and delivers REST APIs |
| **Database Connector** | PyMySQL | `1.1.1` | DBAPI client connecting to XAMPP MariaDB/MySQL port `3307` |
| **Templates** | HTML5 | Modern standard | Renders visual indicators and overlays |
| **Client Script** | Vanilla JS | Modern ES6 | Handles row clicks, dynamic modals, and sends AJAX stock payloads |
| **Styling** | Vanilla CSS3 | Modern CSS | Injects responsive layouts and dark teal-neon styling |

---

## 3. Database Schema

The database `inventory_db` runs on XAMPP MySQL (Port 3307) and holds two tables:

### A. `products` Table
Stores product details and current counts.
```sql
CREATE TABLE IF NOT EXISTS products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    sku VARCHAR(100) UNIQUE NOT NULL,
    category VARCHAR(100),
    quantity INT DEFAULT 0,
    price DECIMAL(10, 2) DEFAULT 0.00,
    min_stock INT DEFAULT 5
);
```

### B. `transactions` Table
Logs stock movements (IN/OUT transactions).
```sql
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT,
    type ENUM('IN', 'OUT') NOT NULL,
    quantity INT NOT NULL,
    date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    notes TEXT,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
);
```

---

## 4. REST API Routing

The backend supports the following endpoints:

-   **`GET /api/stats`**: Aggregates totals (SKU counts, total values, low stock count, out of stock count).
-   **`GET /api/products`**: Retrieves the list of all products.
-   **`POST /api/products`**: Inserts a new product entry.
-   **`DELETE /api/product/<id>`**: Deletes a product.
-   **`POST /api/stock`**: Logs a stock transaction (IN/OUT) and modifies the current product quantity.
-   **`GET /api/transactions`**: Retrieves the list of recent transactions.

---

## 5. UI Style System

- **Dashboard Layout**: Split-screen design dividing the product roster (left) from stock modifiers and recent transaction feeds (right).
- **Color Accent Palette**:
  - Main background: `#0B0E14` (Deep dark)
  - Neon Teal highlight: `#00F2FF`
  - Warning Orange (low stock): `#F59E0B`
  - Neon Red/Pink (out of stock/OUT logs): `#FF073A`

---

## 6. Initializing XAMPP MySQL Database

To initialize the database and tables in XAMPP MySQL (Port 3307) in a single command, execute:
```powershell
mysql -u root -P 3307 -h 127.0.0.1 -e "source d:/Top Mentor/projects/inventory/schema.sql"
```

---

## 7. Execution Guide

### Run Server
Execute the Flask server:
```bash
python "projects/inventory/app.py"
```
Access the application page at:
```text
http://127.0.0.1:5005
```
