from flask import Flask, jsonify, request, render_template
import os
import pymysql
import pymysql.cursors

app = Flask(__name__)

DB_CONFIG = {
    "host": "127.0.0.1",
    "user": "root",
    "password": "",
    "port": 3307,
    "cursorclass": pymysql.cursors.DictCursor
}

def get_db_connection(select_db=True):
    config = DB_CONFIG.copy()
    if select_db:
        config["database"] = "inventory_db"
    return pymysql.connect(**config)

def init_db():
    try:
        conn = get_db_connection(select_db=False)
        with conn.cursor() as cursor:
            cursor.execute("CREATE DATABASE IF NOT EXISTS inventory_db")
        conn.close()

        conn = get_db_connection(select_db=True)
        with conn.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    product_id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    sku VARCHAR(100) UNIQUE NOT NULL,
                    category VARCHAR(100),
                    quantity INT DEFAULT 0,
                    price DECIMAL(10, 2) DEFAULT 0.00,
                    min_stock INT DEFAULT 5
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS transactions (
                    transaction_id INT AUTO_INCREMENT PRIMARY KEY,
                    product_id INT,
                    type ENUM('IN', 'OUT') NOT NULL,
                    quantity INT NOT NULL,
                    date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    notes TEXT,
                    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
                )
            """)
            
            cursor.execute("SELECT COUNT(*) as count FROM products")
            result = cursor.fetchone()
            if result["count"] == 0:
                dummy_products = [
                    ("Core i7 Processor", "PRC-I7-12", "Electronics", 15, 299.99, 5),
                    ("DDR4 16GB RAM", "MEM-DDR4-16", "Electronics", 40, 64.99, 10),
                    ("1TB NVMe SSD", "SSD-NVME-1T", "Electronics", 8, 89.99, 10),
                    ("RTX 4070 GPU", "GPU-RTX-4070", "Electronics", 4, 599.99, 5),
                    ("750W PSU Gold", "PSU-750W-GD", "Electronics", 12, 109.99, 5),
                    ("Mid-Tower PC Case", "CSE-MID-TWR", "Electronics", 18, 79.99, 5),
                    ("Mechanical Keyboard", "KYB-MECH-RGB", "Electronics", 25, 49.99, 10),
                    ("Wireless Mouse", "MSE-WRLS-OPT", "Electronics", 30, 29.99, 10),
                    ("27\" IPS Monitor", "MON-27-IPS", "Electronics", 3, 199.99, 5),
                    ("Cat6 Ethernet Cable 10m", "CBL-CAT6-10", "Electronics", 50, 12.99, 15),
                    ("Ergonomic Office Chair", "FNT-CHR-ERG", "Office Furniture", 7, 149.99, 5),
                    ("Adjustable Standing Desk", "FNT-DSK-ADJ", "Office Furniture", 2, 349.99, 4),
                    ("Mobile Drawer Cabinet", "FNT-CAB-MOB", "Office Furniture", 6, 89.99, 3),
                    ("Dual Monitor Arm Stand", "FNT-ARM-DUAL", "Office Furniture", 10, 59.99, 5),
                    ("Ballpoint Pens 50-Pack", "STN-PEN-BLP", "Stationery", 100, 9.99, 20),
                    ("A5 Lined Notebook", "STN-NTB-A5", "Stationery", 80, 4.99, 15),
                    ("Heavy Duty Stapler", "STN-STP-HDY", "Stationery", 15, 14.99, 5),
                    ("Stainless Steel Scissors", "STN-SCI-SST", "Stationery", 22, 6.99, 5),
                    ("Dry Erase Whiteboard", "STN-WBD-DRY", "Stationery", 5, 39.99, 3),
                    ("Whiteboard Markers 4-Color", "STN-MKR-WBD", "Stationery", 45, 7.99, 10)
                ]
                cursor.executemany("""
                    INSERT INTO products (name, sku, category, quantity, price, min_stock)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, dummy_products)
        conn.commit()
        conn.close()
    except Exception as e:
        print("Database connection initialization failed:", e)

init_db()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/stats")
def get_stats():
    try:
        conn = get_db_connection()
    except Exception:
        return jsonify({
            "db_status": "offline",
            "sku_count": 0,
            "total_valuation": 0.0,
            "low_stock_count": 0,
            "out_of_stock_count": 0
        })
        
    with conn.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) as sku_count FROM products")
        skus = cursor.fetchone()["sku_count"]

        cursor.execute("SELECT SUM(quantity * price) as val FROM products")
        val = cursor.fetchone()["val"] or 0.0

        cursor.execute("SELECT COUNT(*) as low FROM products WHERE quantity < min_stock AND quantity > 0")
        low = cursor.fetchone()["low"]

        cursor.execute("SELECT COUNT(*) as empty FROM products WHERE quantity = 0")
        empty = cursor.fetchone()["empty"]
    conn.close()
    return jsonify({
        "db_status": "online",
        "sku_count": int(skus),
        "total_valuation": float(val),
        "low_stock_count": int(low),
        "out_of_stock_count": int(empty)
    })

@app.route("/api/products")
def get_products():
    try:
        conn = get_db_connection()
    except Exception:
        return jsonify([])
        
    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM products")
        products = cursor.fetchall()
    conn.close()
    return jsonify(products)

@app.route("/api/products", methods=["POST"])
def add_product():
    data = request.json
    name = data["name"]
    sku = data["sku"]
    category = data["category"]
    quantity = int(data["quantity"])
    price = float(data["price"])
    min_stock = int(data["min_stock"])

    try:
        conn = get_db_connection()
    except Exception:
        return jsonify({"error": "Database connection offline. Please start XAMPP MySQL on port 3307."}), 503

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO products (name, sku, category, quantity, price, min_stock)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (name, sku, category, quantity, price, min_stock))
        conn.commit()
        status = "success"
    except Exception as e:
        conn.rollback()
        status = str(e)
    finally:
        conn.close()

    if status == "success":
        return jsonify({"message": "Product added successfully"}), 201
    return jsonify({"error": status}), 400

@app.route("/api/product/<int:product_id>", methods=["PUT", "DELETE"])
def modify_product(product_id):
    try:
        conn = get_db_connection()
    except Exception:
        return jsonify({"error": "Database connection offline."}), 503
        
    try:
        if request.method == "DELETE":
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM products WHERE product_id = %s", (product_id,))
            conn.commit()
            return jsonify({"message": "Product deleted successfully"})
        
        data = request.json
        name = data["name"]
        category = data["category"]
        price = float(data["price"])
        min_stock = int(data["min_stock"])

        with conn.cursor() as cursor:
            cursor.execute("""
                UPDATE products 
                SET name = %s, category = %s, price = %s, min_stock = %s 
                WHERE product_id = %s
            """, (name, category, price, min_stock, product_id))
        conn.commit()
        return jsonify({"message": "Product updated successfully"})
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()

@app.route("/api/stock", methods=["POST"])
def adjust_stock():
    data = request.json
    product_id = int(data["product_id"])
    txn_type = data["type"]
    qty = int(data["quantity"])
    notes = data.get("notes", "")

    if txn_type not in ["IN", "OUT"] or qty <= 0:
        return jsonify({"error": "Invalid adjustment parameters"}), 400

    try:
        conn = get_db_connection()
    except Exception:
        return jsonify({"error": "Database connection offline."}), 503

    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT quantity FROM products WHERE product_id = %s", (product_id,))
            prod = cursor.fetchone()
            if not prod:
                return jsonify({"error": "Product not found"}), 404
            
            curr_qty = prod["quantity"]
            if txn_type == "OUT" and curr_qty < qty:
                return jsonify({"error": f"Insufficient stock. Available: {curr_qty}"}), 400
            
            new_qty = (curr_qty + qty) if txn_type == "IN" else (curr_qty - qty)
            
            cursor.execute("UPDATE products SET quantity = %s WHERE product_id = %s", (new_qty, product_id))
            cursor.execute("""
                INSERT INTO transactions (product_id, type, quantity, notes)
                VALUES (%s, %s, %s, %s)
            """, (product_id, txn_type, qty, notes))
            
        conn.commit()
        return jsonify({"message": "Stock adjusted successfully", "new_quantity": new_qty})
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()

@app.route("/api/transactions")
def get_transactions():
    try:
        conn = get_db_connection()
    except Exception:
        return jsonify([])
        
    with conn.cursor() as cursor:
        cursor.execute("""
            SELECT t.transaction_id, t.product_id, t.type, t.quantity, 
                   DATE_FORMAT(t.date, '%Y-%m-%d %H:%M:%S') as date, t.notes,
                   p.name as product_name, p.sku 
            FROM transactions t 
            JOIN products p ON t.product_id = p.product_id 
            ORDER BY t.date DESC LIMIT 50
        """)
        txns = cursor.fetchall()
    conn.close()
    return jsonify(txns)

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5005)
