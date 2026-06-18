from flask import Flask, redirect, url_for
import sqlite3

app = Flask(__name__)
cart = []

def get_connection():
    connection = sqlite3.connect("ecommerce.db")
    connection.row_factory = sqlite3.Row
    return connection

def get_products():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()
    connection.close()
    return products

def page_layout(content):
    return f"""
    <!DOCTYPE html>
    <html lang="tr">
    <head>
        <meta charset="UTF-8">
        <title>E-Ticaret Mağazası</title>
        <style>
            body {{
                margin: 0;
                font-family: Arial, sans-serif;
                background: #f4f6f8;
                color: #222;
            }}
            .navbar {{
                background: #111827;
                color: white;
                padding: 18px 50px;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }}
            .navbar a {{
                color: white;
                text-decoration: none;
                margin-left: 20px;
                font-weight: bold;
            }}
            .hero {{
                background: linear-gradient(135deg, #2563eb, #1e40af);
                color: white;
                padding: 50px;
                text-align: center;
            }}
            .hero h1 {{
                margin: 0;
                font-size: 40px;
            }}
            .hero p {{
                font-size: 18px;
            }}
            .container {{
                max-width: 1100px;
                margin: 30px auto;
                padding: 0 20px;
            }}
            .products {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
                gap: 20px;
            }}
            .card {{
                background: white;
                border-radius: 14px;
                padding: 22px;
                box-shadow: 0 6px 16px rgba(0,0,0,0.08);
            }}
            .card h3 {{
                margin-top: 0;
                color: #111827;
            }}
            .price {{
                font-size: 22px;
                font-weight: bold;
                color: #2563eb;
            }}
            .stock {{
                color: #555;
            }}
            .button {{
                display: inline-block;
                margin-top: 12px;
                background: #2563eb;
                color: white;
                padding: 10px 16px;
                border-radius: 8px;
                text-decoration: none;
                font-weight: bold;
            }}
            .button:hover {{
                background: #1e40af;
            }}
            .secondary {{
                background: #374151;
            }}
            .danger {{
                background: #16a34a;
            }}
            .cart-item {{
                background: white;
                padding: 18px;
                border-radius: 12px;
                margin-bottom: 15px;
                box-shadow: 0 4px 12px rgba(0,0,0,0.06);
            }}
            .total {{
                background: white;
                padding: 20px;
                border-radius: 12px;
                font-size: 24px;
                font-weight: bold;
                margin-top: 20px;
            }}
        </style>
    </head>
    <body>
        <div class="navbar">
            <div><strong>MiniTech Store</strong></div>
            <div>
                <a href="/">Ürünler</a>
                <a href="/cart">Sepet</a>
                <a href="/orders">Siparişler</a>
            </div>
        </div>
        {content}
    </body>
    </html>
    """

@app.route("/")
def home():
    products = get_products()

    content = """
    <div class="hero">
        <h1>MiniTech Store</h1>
        <p>Flask ve SQLite ile geliştirilmiş temel e-ticaret platformu</p>
    </div>
    <div class="container">
        <h2>Ürünler</h2>
        <div class="products">
    """

    for product in products:
        content += f"""
        <div class="card">
            <h3>{product['name']}</h3>
            <p class="price">{product['price']} TL</p>
            <p class="stock">Stok: {product['stock']}</p>
            <a class="button" href="/add_to_cart/{product['id']}">Sepete Ekle</a>
        </div>
        """

    content += """
        </div>
    </div>
    """

    return page_layout(content)

@app.route("/add_to_cart/<int:product_id>")
def add_to_cart(product_id):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
    product = cursor.fetchone()
    connection.close()

    if product and product["stock"] > 0:
        cart.append({
            "id": product["id"],
            "name": product["name"],
            "price": product["price"],
            "stock": product["stock"]
        })

    return redirect(url_for("home"))

@app.route("/cart")
def view_cart():
    content = """
    <div class="container">
        <h1>Sepetim</h1>
        <a class="button secondary" href="/">Alışverişe Devam Et</a>
    """

    if len(cart) == 0:
        content += "<p>Sepet boş.</p></div>"
        return page_layout(content)

    total = 0

    for item in cart:
        content += f"""
        <div class="cart-item">
            <h3>{item['name']}</h3>
            <p>{item['price']} TL</p>
        </div>
        """
        total += item["price"]

    content += f"""
        <div class="total">Toplam Tutar: {total} TL</div>
        <a class="button danger" href="/checkout">Siparişi Tamamla</a>
    </div>
    """

    return page_layout(content)

@app.route("/checkout")
def checkout():
    if len(cart) == 0:
        return page_layout("""
        <div class="container">
            <h1>Sepet boş. Sipariş oluşturulamadı.</h1>
            <a class="button" href="/">Geri dön</a>
        </div>
        """)

    total = sum(item["price"] for item in cart)

    connection = get_connection()
    cursor = connection.cursor()

    for item in cart:
        cursor.execute(
            "UPDATE products SET stock = stock - 1 WHERE id = ? AND stock > 0",
            (item["id"],)
        )

    cursor.execute(
        "INSERT INTO orders (total_price) VALUES (?)",
        (total,)
    )

    connection.commit()
    connection.close()
    cart.clear()

    return page_layout(f"""
    <div class="container">
        <h1>Sipariş başarıyla oluşturuldu.</h1>
        <div class="total">Toplam Tutar: {total} TL</div>
        <a class="button" href="/">Ana Sayfaya Dön</a>
    </div>
    """)

@app.route("/orders")
def orders():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM orders")
    orders = cursor.fetchall()
    connection.close()

    content = """
    <div class="container">
        <h1>Siparişler</h1>
        <a class="button secondary" href="/">Ana Sayfa</a>
    """

    if len(orders) == 0:
        content += "<p>Henüz sipariş yok.</p></div>"
        return page_layout(content)

    for order in orders:
        content += f"""
        <div class="cart-item">
            <h3>Sipariş No: {order['id']}</h3>
            <p>Toplam Tutar: {order['total_price']} TL</p>
        </div>
        """

    content += "</div>"
    return page_layout(content)

if __name__ == "__main__":
    app.run(debug=True)