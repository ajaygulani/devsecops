r"""
ShopMono - a deliberately MONOLITHIC online shop (teaching example).

Everything lives in this one file and runs as ONE process:

    +-------------------------------------------------------------+
    |                     app.py  (one Flask app)                 |
    |                                                             |
    |   Web UI (HTML)      JSON API         Health check          |
    |        \                |                 /                 |
    |         +---------------+----------------+                  |
    |         |                                                   |
    |   [ Catalogue logic ]  <-- direct function calls -->        |
    |   [ Search logic    ]                                       |
    |   [ Cart logic      ]                                       |
    |         |                         |                         |
    |   data/products.json        in-memory CARTS dict            |
    +-------------------------------------------------------------+

Things to point out to students (these change in the microservices version):
  * One codebase, one deployable unit, one runtime, one language.
  * The cart calls the catalogue with a plain Python function call
    (get_product), not over the network.
  * Every module shares the same memory, config and secret key.
  * A bug or vulnerability in any part can take down or expose ALL of it.
  * To scale the cart you must scale the whole app, and the in-memory
    cart store means you can't simply run multiple copies.
"""

import json
import os
import secrets
import uuid
from pathlib import Path

from flask import (
    Flask,
    abort,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

BASE_DIR = Path(__file__).resolve().parent
PRODUCTS_FILE = BASE_DIR / "data" / "products.json"
MAX_QTY_PER_ITEM = 99

app = Flask(__name__)
# Secrets come from the environment, never hard-coded in source.
# The random fallback is fine for a local demo but logs everyone out on restart.
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)


# =============================================================================
# CATALOGUE "MODULE"  (reads the JSON file that acts as our database)
# =============================================================================
def load_products():
    """Read every product from the JSON 'database'."""
    with PRODUCTS_FILE.open(encoding="utf-8") as f:
        return json.load(f)["products"]


def get_product(product_id):
    """Return one product by id, or None if it doesn't exist."""
    for product in load_products():
        if product["id"] == product_id:
            return product
    return None


def get_categories():
    return sorted({p["category"] for p in load_products()})


# =============================================================================
# SEARCH "MODULE"
# =============================================================================
def search_products(query="", category=""):
    """Case-insensitive search over name, description and category."""
    query = (query or "").strip().lower()
    category = (category or "").strip().lower()
    results = []
    for p in load_products():
        if category and p["category"].lower() != category:
            continue
        haystack = f'{p["name"]} {p["description"]} {p["category"]}'.lower()
        if query and query not in haystack:
            continue
        results.append(p)
    return results


# =============================================================================
# CART "MODULE"
# =============================================================================
# Server-side cart store: {cart_id: {product_id: quantity}}
# Kept in this process's memory -> lost on restart and not shared between
# replicas. That's a classic monolith scaling limitation worth discussing.
CARTS = {}


class CartError(Exception):
    """Raised when a cart operation isn't allowed (bad id, no stock, ...)."""


def current_cart_id():
    """Each browser gets a random cart id stored in its signed session cookie."""
    if "cart_id" not in session:
        session["cart_id"] = uuid.uuid4().hex
    return session["cart_id"]


def get_cart():
    return CARTS.setdefault(current_cart_id(), {})


def _validate_quantity(quantity):
    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        raise CartError("Quantity must be a whole number.")
    if quantity < 0 or quantity > MAX_QTY_PER_ITEM:
        raise CartError(f"Quantity must be between 0 and {MAX_QTY_PER_ITEM}.")
    return quantity


def add_to_cart(product_id, quantity=1):
    """Add an item, or increase its quantity if it's already in the cart."""
    quantity = _validate_quantity(quantity)
    if quantity == 0:
        raise CartError("Quantity must be at least 1.")
    product = get_product(product_id)  # <-- direct in-process call to catalogue
    if product is None:
        raise CartError("That product doesn't exist.")
    cart = get_cart()
    new_qty = cart.get(product_id, 0) + quantity
    if new_qty > product["stock"]:
        raise CartError(f'Only {product["stock"]} of "{product["name"]}" in stock.')
    cart[product_id] = new_qty
    return product, new_qty


def update_cart_item(product_id, quantity):
    """Set an item's quantity. A quantity of 0 removes it."""
    quantity = _validate_quantity(quantity)
    cart = get_cart()
    if product_id not in cart:
        raise CartError("That item isn't in your cart.")
    if quantity == 0:
        del cart[product_id]
        return None
    product = get_product(product_id)
    if quantity > product["stock"]:
        raise CartError(f'Only {product["stock"]} of "{product["name"]}" in stock.')
    cart[product_id] = quantity
    return quantity


def remove_from_cart(product_id):
    cart = get_cart()
    if product_id not in cart:
        raise CartError("That item isn't in your cart.")
    del cart[product_id]


def cart_summary():
    """Join cart quantities with product details and work out totals."""
    lines = []
    total = 0.0
    for product_id, qty in get_cart().items():
        product = get_product(product_id)
        if product is None:  # product was removed from the 'database'
            continue
        line_total = round(product["price"] * qty, 2)
        total += line_total
        lines.append(
            {
                "product_id": product_id,
                "name": product["name"],
                "unit_price": product["price"],
                "quantity": qty,
                "line_total": line_total,
                "stock": product["stock"],
            }
        )
    return {
        "items": lines,
        "item_count": sum(line["quantity"] for line in lines),
        "total": round(total, 2),
    }


@app.context_processor
def inject_cart_count():
    """Make the cart badge count available to every template."""
    return {"cart_count": cart_summary()["item_count"]}


# =============================================================================
# WEB UI ROUTES (HTML)
# =============================================================================
@app.get("/")
def index():
    query = request.args.get("q", "")
    category = request.args.get("category", "")
    products = search_products(query, category)
    return render_template(
        "index.html",
        products=products,
        query=query,
        category=category,
        categories=get_categories(),
    )


@app.get("/cart")
def view_cart():
    return render_template("cart.html", cart=cart_summary())


@app.post("/cart/add")
def cart_add():
    try:
        product, qty = add_to_cart(
            request.form.get("product_id", type=int),
            request.form.get("quantity", 1),
        )
        flash(f'Added "{product["name"]}" (now {qty} in cart).', "success")
    except CartError as e:
        flash(str(e), "error")
    return redirect(request.referrer or url_for("index"))


@app.post("/cart/update")
def cart_update():
    try:
        update_cart_item(
            request.form.get("product_id", type=int),
            request.form.get("quantity"),
        )
        flash("Cart updated.", "success")
    except CartError as e:
        flash(str(e), "error")
    return redirect(url_for("view_cart"))


@app.post("/cart/remove")
def cart_remove():
    try:
        remove_from_cart(request.form.get("product_id", type=int))
        flash("Item removed.", "success")
    except CartError as e:
        flash(str(e), "error")
    return redirect(url_for("view_cart"))


# =============================================================================
# JSON API ROUTES  (handy for curl demos and for comparing with microservices)
# =============================================================================
@app.get("/api/products")
def api_products():
    return jsonify(search_products(request.args.get("q"), request.args.get("category")))


@app.get("/api/products/<int:product_id>")
def api_product(product_id):
    product = get_product(product_id)
    if product is None:
        abort(404)
    return jsonify(product)


@app.get("/api/cart")
def api_cart():
    return jsonify(cart_summary())


@app.post("/api/cart/items")
def api_cart_add():
    data = request.get_json(silent=True) or {}
    try:
        add_to_cart(data.get("product_id"), data.get("quantity", 1))
    except CartError as e:
        return jsonify(error=str(e)), 400
    return jsonify(cart_summary()), 201


@app.patch("/api/cart/items/<int:product_id>")
def api_cart_update(product_id):
    data = request.get_json(silent=True) or {}
    try:
        update_cart_item(product_id, data.get("quantity"))
    except CartError as e:
        return jsonify(error=str(e)), 400
    return jsonify(cart_summary())


@app.delete("/api/cart/items/<int:product_id>")
def api_cart_remove(product_id):
    try:
        remove_from_cart(product_id)
    except CartError as e:
        return jsonify(error=str(e)), 404
    return jsonify(cart_summary())


@app.get("/health")
def health():
    # One health check for the WHOLE application - if this is down, everything is.
    return jsonify(status="ok", service="shop-monolith")


@app.errorhandler(404)
def not_found(_e):
    if request.path.startswith("/api/"):
        return jsonify(error="Not found"), 404
    return render_template("404.html"), 404


if __name__ == "__main__":
    # debug=False by default: Flask's debugger allows code execution if exposed.
    debug = os.environ.get("FLASK_DEBUG") == "1"
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5000)), debug=debug)
