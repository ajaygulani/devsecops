r"""
Cart Service - handles shopping cart operations.

In a microservices architecture:
  * This service owns cart state and all cart operations (add/update/remove).
  * It runs independently with its own process and port.
  * Communicates with the search service over HTTP to validate products and get pricing.
  * Can be scaled independently (though in-memory storage would need Redis/DB for that).
  * Has its own health check and can fail without taking down search or frontend.

Architecture changes from monolith:
  - Cart logic extracted into its own service
  - Calls search service via HTTP instead of direct function calls
  - Independent deployment and scaling
  - Service-to-service communication over the network
  - Each cart identified by cart_id in the URL (sent by frontend)
"""

import os
import requests
from flask import Flask, abort, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Configuration - in production this would come from environment or service discovery
SEARCH_SERVICE_URL = os.environ.get("SEARCH_SERVICE_URL", "http://localhost:5001")
MAX_QTY_PER_ITEM = 99

# In-memory cart storage: {cart_id: {product_id: quantity}}
# In production, this would be Redis, DynamoDB, or another shared data store
CARTS = {}


# =============================================================================
# CART ERROR HANDLING
# =============================================================================
class CartError(Exception):
    """Raised when a cart operation isn't allowed."""


# =============================================================================
# SERVICE-TO-SERVICE COMMUNICATION
# =============================================================================
def get_product_from_search_service(product_id):
    """
    Call the search service to get product details.
    This is a KEY difference from the monolith - instead of calling
    get_product() directly, we make an HTTP request to another service.
    """
    try:
        response = requests.get(
            f"{SEARCH_SERVICE_URL}/api/products/{product_id}",
            timeout=5
        )
        if response.status_code == 404:
            return None
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        # In production, you'd have retry logic, circuit breakers, etc.
        raise CartError(f"Could not reach search service: {e}")


# =============================================================================
# CART BUSINESS LOGIC
# =============================================================================
def get_cart(cart_id):
    """Get a cart by ID, creating it if it doesn't exist."""
    return CARTS.setdefault(cart_id, {})


def _validate_quantity(quantity):
    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        raise CartError("Quantity must be a whole number.")
    if quantity < 0 or quantity > MAX_QTY_PER_ITEM:
        raise CartError(f"Quantity must be between 0 and {MAX_QTY_PER_ITEM}.")
    return quantity


def add_to_cart(cart_id, product_id, quantity=1):
    """Add an item or increase its quantity."""
    quantity = _validate_quantity(quantity)
    if quantity == 0:
        raise CartError("Quantity must be at least 1.")
    
    # Network call to search service (instead of local function call)
    product = get_product_from_search_service(product_id)
    if product is None:
        raise CartError("That product doesn't exist.")
    
    cart = get_cart(cart_id)
    new_qty = cart.get(product_id, 0) + quantity
    if new_qty > product["stock"]:
        raise CartError(f'Only {product["stock"]} of "{product["name"]}" in stock.')
    cart[product_id] = new_qty
    return product, new_qty


def update_cart_item(cart_id, product_id, quantity):
    """Set an item's quantity. Quantity of 0 removes it."""
    quantity = _validate_quantity(quantity)
    cart = get_cart(cart_id)
    
    if product_id not in cart:
        raise CartError("That item isn't in your cart.")
    
    if quantity == 0:
        del cart[product_id]
        return None
    
    product = get_product_from_search_service(product_id)
    if product is None:
        raise CartError("That product no longer exists.")
    
    if quantity > product["stock"]:
        raise CartError(f'Only {product["stock"]} of "{product["name"]}" in stock.')
    cart[product_id] = quantity
    return quantity


def remove_from_cart(cart_id, product_id):
    """Remove an item from the cart."""
    cart = get_cart(cart_id)
    if product_id not in cart:
        raise CartError("That item isn't in your cart.")
    del cart[product_id]


def cart_summary(cart_id):
    """
    Build cart summary with product details.
    Makes multiple calls to search service to enrich cart data with
    product names, prices, etc. In production you'd batch this or cache it.
    """
    lines = []
    total = 0.0
    cart = get_cart(cart_id)
    
    for product_id, qty in cart.items():
        product = get_product_from_search_service(product_id)
        if product is None:  # product was deleted
            continue
        line_total = round(product["price"] * qty, 2)
        total += line_total
        lines.append({
            "product_id": product_id,
            "name": product["name"],
            "unit_price": product["price"],
            "quantity": qty,
            "line_total": line_total,
            "stock": product["stock"],
        })
    
    return {
        "items": lines,
        "item_count": sum(line["quantity"] for line in lines),
        "total": round(total, 2),
    }


# =============================================================================
# REST API ENDPOINTS
# =============================================================================
@app.get("/api/cart/<cart_id>")
def api_get_cart(cart_id):
    """Get cart summary with all items and totals."""
    try:
        return jsonify(cart_summary(cart_id))
    except CartError as e:
        return jsonify(error=str(e)), 500


@app.post("/api/cart/<cart_id>/items")
def api_add_to_cart(cart_id):
    """Add an item to the cart."""
    data = request.get_json(silent=True) or {}
    try:
        add_to_cart(
            cart_id,
            data.get("product_id"),
            data.get("quantity", 1)
        )
    except CartError as e:
        return jsonify(error=str(e)), 400
    return jsonify(cart_summary(cart_id)), 201


@app.patch("/api/cart/<cart_id>/items/<int:product_id>")
def api_update_cart_item(cart_id, product_id):
    """Update quantity of an item in the cart."""
    data = request.get_json(silent=True) or {}
    try:
        update_cart_item(cart_id, product_id, data.get("quantity"))
    except CartError as e:
        return jsonify(error=str(e)), 400
    return jsonify(cart_summary(cart_id))


@app.delete("/api/cart/<cart_id>/items/<int:product_id>")
def api_remove_from_cart(cart_id, product_id):
    """Remove an item from the cart."""
    try:
        remove_from_cart(cart_id, product_id)
    except CartError as e:
        return jsonify(error=str(e)), 404
    return jsonify(cart_summary(cart_id))


@app.get("/health")
def health():
    """Health check endpoint."""
    # In production, you might also check connectivity to search service
    return jsonify(status="ok", service="cart-service")


@app.errorhandler(404)
def not_found(_e):
    return jsonify(error="Not found"), 404


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5002))
    debug = os.environ.get("FLASK_DEBUG") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
