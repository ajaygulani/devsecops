r"""
Search Service - handles product catalogue and search operations.

In a microservices architecture:
  * This service owns the product data and all search/query operations.
  * It runs independently with its own process, port, and can be scaled separately.
  * Other services (like cart) call this over HTTP/REST, not direct function calls.
  * Can be deployed, updated, and monitored independently.
  * Has its own health check endpoint.

Architecture change from monolith:
  - Catalogue and search logic extracted into their own service
  - Products data moved to this service's data directory
  - Exposes REST API instead of Python function calls
  - Can use different tech stack, database, or programming language
"""

import json
import os
from pathlib import Path

from flask import Flask, abort, jsonify, request
from flask_cors import CORS

BASE_DIR = Path(__file__).resolve().parent
PRODUCTS_FILE = BASE_DIR / "data" / "products.json"

app = Flask(__name__)
# Enable CORS so the frontend (served from a different origin) can call this API
CORS(app)


# =============================================================================
# PRODUCT DATA ACCESS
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
    """Return all unique product categories."""
    return sorted({p["category"] for p in load_products()})


# =============================================================================
# SEARCH LOGIC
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
# REST API ENDPOINTS
# =============================================================================
@app.get("/api/products")
def api_products():
    """Search/list products with optional query and category filters."""
    return jsonify(search_products(request.args.get("q"), request.args.get("category")))


@app.get("/api/products/<int:product_id>")
def api_product(product_id):
    """Get a single product by ID."""
    product = get_product(product_id)
    if product is None:
        abort(404)
    return jsonify(product)


@app.get("/api/categories")
def api_categories():
    """Get all available product categories."""
    return jsonify(get_categories())


@app.get("/health")
def health():
    """Health check endpoint for monitoring and load balancers."""
    return jsonify(status="ok", service="search-service")


@app.errorhandler(404)
def not_found(_e):
    return jsonify(error="Not found"), 404


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    debug = os.environ.get("FLASK_DEBUG") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
