import sqlite3
import os


def initialize_database(db_name='shop.db'):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(base_dir, db_name)
    db_connection = sqlite3.connect(db_path)
    db_operation = db_connection.cursor()

    db_operation.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            name TEXT,
            email TEXT,
            phone TEXT,
            role TEXT,
            login_id TEXT,
            password_hash TEXT
        )
    """)

    db_operation.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id TEXT PRIMARY KEY,
            name TEXT
        )
    """)

    db_operation.execute("""
        CREATE TABLE IF NOT EXISTS products (
            sku TEXT PRIMARY KEY,
            name TEXT,
            desc TEXT,
            price REAL,
            category_id TEXT,
            FOREIGN KEY (category_id) REFERENCES categories (id)
        )
    """)

    db_operation.execute("""
        CREATE TABLE IF NOT EXISTS inventory (
            sku TEXT PRIMARY KEY,
            stock_level INTEGER,
            FOREIGN KEY (sku) REFERENCES products (sku)
        )
    """)

    db_operation.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id TEXT PRIMARY KEY,
            customer_id TEXT,
            status TEXT,
            total REAL,
            delivery_address TEXT,
            invoice_id TEXT,
            invoice_issued TEXT,
            tracking_number TEXT,
            shipment_status TEXT,
            FOREIGN KEY (customer_id) REFERENCES users (id)
        )
    """)

    db_operation.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            order_id TEXT,
            sku TEXT,
            quantity INTEGER,
            unit_price_snapshot REAL,
            FOREIGN KEY (order_id) REFERENCES orders (id),
            FOREIGN KEY (sku) REFERENCES products (sku),
            PRIMARY KEY (order_id, sku)
        )
    """)

    db_operation.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id TEXT PRIMARY KEY,
            order_id TEXT,
            amount REAL,
            provider_name TEXT,
            FOREIGN KEY (order_id) REFERENCES orders (id)
        )
    """)

    db_operation.execute("INSERT OR IGNORE INTO categories (id, name) VALUES ('C1', 'Snacks')")
    db_operation.execute("INSERT OR IGNORE INTO categories (id, name) VALUES ('C2', 'Drinks')")
    db_operation.execute("INSERT OR IGNORE INTO categories (id, name) VALUES ('C3', 'Electronics')")
    db_operation.execute("INSERT OR IGNORE INTO categories (id, name) VALUES ('C4', 'Personal Care')")

    db_operation.execute("INSERT OR IGNORE INTO products (sku, name, desc, price, category_id) VALUES ('P1', 'Potato Chips', 'Crispy salted potato chips, 150g', 3.50, 'C1')")
    db_operation.execute("INSERT OR IGNORE INTO products (sku, name, desc, price, category_id) VALUES ('P2', 'Chocolate Bar', '70% Dark cocoa premium Swiss chocolate', 4.50, 'C1')")
    db_operation.execute("INSERT OR IGNORE INTO products (sku, name, desc, price, category_id) VALUES ('P3', 'Energy Drink', 'Sugar-free performance energy beverage', 4.20, 'C2')")
    db_operation.execute("INSERT OR IGNORE INTO products (sku, name, desc, price, category_id) VALUES ('P4', 'Orange Juice', '100% freshly squeezed orange juice, 1L', 6.00, 'C2')")
    db_operation.execute("INSERT OR IGNORE INTO products (sku, name, desc, price, category_id) VALUES ('P5', 'Charging Cable', 'Fast charging durable USB-C cable, 1m', 15.00, 'C3')")
    db_operation.execute("INSERT OR IGNORE INTO products (sku, name, desc, price, category_id) VALUES ('P6', 'Toothbrush', 'Eco-friendly bamboo toothbrush, soft bristles', 5.00, 'C4')")

    # Seed accounts
    db_operation.execute("INSERT OR IGNORE INTO users (id, name, email, phone, role, login_id, password_hash) VALUES ('S1', 'Admin', 'admin@store.com', '555', 'StaffMember', 'admin', 'admin')")
    db_operation.execute("INSERT OR IGNORE INTO users (id, name, email, phone, role, login_id, password_hash) VALUES ('C1', 'test', 'test@store.com', '1232', 'Customer', 'test', 'test')")

    db_operation.execute("INSERT OR IGNORE INTO users (id, name, email, phone, role, login_id, password_hash) VALUES ('U1', 'Akshaay Dev Singh', 'akshaay@student.swin.edu.au', '0412345678', 'Customer', 'user1', 'pass1')")
    db_operation.execute("INSERT OR IGNORE INTO users (id, name, email, phone, role, login_id, password_hash) VALUES ('U2', 'Adnaan Ayaz Shaikh', 'adnaan@student.swin.edu.au', '0412345679', 'Customer', 'user2', 'pass2')")

    db_operation.execute("INSERT OR IGNORE INTO inventory (sku, stock_level) VALUES ('P1', 15)")
    db_operation.execute("INSERT OR IGNORE INTO inventory (sku, stock_level) VALUES ('P2', 8)")
    db_operation.execute("INSERT OR IGNORE INTO inventory (sku, stock_level) VALUES ('P3', 25)")
    db_operation.execute("INSERT OR IGNORE INTO inventory (sku, stock_level) VALUES ('P4', 12)")
    db_operation.execute("INSERT OR IGNORE INTO inventory (sku, stock_level) VALUES ('P5', 5)")
    db_operation.execute("INSERT OR IGNORE INTO inventory (sku, stock_level) VALUES ('P6', 20)")

    db_connection.commit()
    db_connection.close()
    print("Database initialized successfully.")

if __name__ == "__main__":
    initialize_database()
