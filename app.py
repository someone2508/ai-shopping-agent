from flask import Flask, jsonify, render_template, abort
from catalog import PRODUCTS

app = Flask(__name__)

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/api/products")
def products_api():
    return jsonify(PRODUCTS)

@app.get("/product/<product_id>")
def product_detail(product_id):
    product = next((p for p in PRODUCTS if p["id"] == product_id), None)
    if product is None:
        abort(404)
    return render_template("product.html", product=product)

@app.get("/health")
def health():
    return jsonify({"status": "ok", "products": len(PRODUCTS)})

if __name__ == "__main__":
    # Local-only demo server. Do not expose the Flask development server publicly.
    app.run(host="127.0.0.1", port=5000, debug=False)
