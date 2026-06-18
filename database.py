import sqlite3

connection = sqlite3.connect("ecommerce.db")
cursor = connection.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    price REAL NOT NULL,
    stock INTEGER NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    total_price REAL NOT NULL
)
""")

cursor.execute("DELETE FROM products")

products = [
    (1, "iPhone 16", 79999, 10),
    (2, "MacBook Air M4", 49999, 8),
    (3, "AirPods Pro 2", 9999, 20),
    (4, "iPad Air", 24999, 15),
    (5, "Apple Watch Series 10", 18999, 12)
]

cursor.executemany("""
INSERT INTO products (id, name, price, stock)
VALUES (?, ?, ?, ?)
""", products)

connection.commit()
connection.close()

print("Ürün ve sipariş tabloları başarıyla oluşturuldu.")