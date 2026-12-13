# Side-by-Side Code Comparison

This document shows key code differences between the monolithic and microservices implementations.

## 1. Product Retrieval

### Monolith: Direct Function Call

```python
# In monolith/app.py
def get_product(product_id):
    """Return one product by id, or None if it doesn't exist."""
    for product in load_products():
        if product["id"] == product_id:
            return product
    return None

def add_to_cart(product_id, quantity=1):
    # Direct function call - happens in same process
    product = get_product(product_id)  # ← Local call, microseconds
    if product is None:
        raise CartError("That product doesn't exist.")
    # ... rest of logic
```

**Characteristics:**
- 🚀 Fast: No network overhead
- 🔗 Tight coupling: Cart depends on catalogue module
- 📦 Same process: Shares memory and state

### Microservices: HTTP API Call

```python
# In microservices/cart-service/app.py
def get_product_from_search_service(product_id):
    """
    Call the search service to get product details.
    Network call replaces function call.
    """
    try:
        response = requests.get(
            f"{SEARCH_SERVICE_URL}/api/products/{product_id}",
            timeout=5  # Need timeout!
        )
        if response.status_code == 404:
            return None
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        # Need to handle network failures
        raise CartError(f"Could not reach search service: {e}")

def add_to_cart(cart_id, product_id, quantity=1):
    # Network call to another service
    product = get_product_from_search_service(product_id)  # ← HTTP, milliseconds
    if product is None:
        raise CartError("That product doesn't exist.")
    # ... rest of logic
```

**Characteristics:**
- 🌐 Network latency: Milliseconds instead of microseconds
- 🔌 Loose coupling: Services are independent
- 🛡️ Error handling: Must handle timeouts, network failures
- 🔧 Configuration: Need service URLs
- 📊 Observability: Can monitor inter-service calls

---

## 2. Cart Storage

### Monolith: Shared In-Memory Dictionary

```python
# In monolith/app.py
# Simple in-memory storage - all code has direct access
CARTS = {}

def get_cart():
    """Direct access to shared memory."""
    if "cart_id" not in session:
        session["cart_id"] = uuid.uuid4().hex
    cart_id = session["cart_id"]
    return CARTS.setdefault(cart_id, {})

def add_to_cart(product_id, quantity=1):
    cart = get_cart()  # Direct dictionary access
    cart[product_id] = cart.get(product_id, 0) + quantity
```

**Characteristics:**
- ⚡ Instant access
- 🧠 Shared memory
- ⚠️ Lost on restart
- 🚫 Can't scale horizontally (each instance has own CARTS)

### Microservices: Service-Owned Storage

```python
# In microservices/cart-service/app.py
# Each service owns its data
CARTS = {}

def get_cart(cart_id):
    """
    Cart ID passed explicitly (from client).
    No shared session - stateless service.
    """
    return CARTS.setdefault(cart_id, {})

@app.post("/api/cart/<cart_id>/items")
def api_add_to_cart(cart_id):
    """
    Cart ID in URL - client tells us which cart.
    Frontend manages cart_id in localStorage.
    """
    data = request.get_json()
    add_to_cart(cart_id, data.get("product_id"), data.get("quantity", 1))
    return jsonify(cart_summary(cart_id)), 201
```

**Frontend manages cart ID:**
```javascript
// In microservices/frontend/api.js
function getCartId() {
    let cartId = localStorage.getItem('cart_id');
    if (!cartId) {
        cartId = generateId();
        localStorage.setItem('cart_id', cartId);
    }
    return cartId;
}

async getCart() {
    const cartId = getCartId();
    const url = `${CONFIG.CART_SERVICE_URL}/api/cart/${cartId}`;
    const response = await fetch(url);
    return response.json();
}
```

**Characteristics:**
- 🔑 Explicit cart identification
- 🌐 Stateless service (can scale horizontally)
- 💾 Still in-memory (would use Redis in production)
- 🎯 Service owns its data domain

---

## 3. User Interface

### Monolith: Server-Side Templates

```html
<!-- In monolith/templates/index.html -->
{% extends "base.html" %}
{% block content %}
<form class="search" method="get" action="{{ url_for('index') }}">
  <input type="search" name="q" value="{{ query }}">
  <button type="submit">Search</button>
</form>

<div class="grid">
  {% for p in products %}  <!-- Server renders HTML -->
    <div class="card">
      <h3>{{ p.name }}</h3>
      <p>{{ p.description }}</p>
      <form method="post" action="{{ url_for('cart_add') }}">
        <input type="hidden" name="product_id" value="{{ p.id }}">
        <button type="submit">Add to cart</button>
      </form>
    </div>
  {% endfor %}
</div>
{% endblock %}
```

```python
# In monolith/app.py
@app.get("/")
def index():
    query = request.args.get("q", "")
    products = search_products(query)  # Function call
    # Server renders template with data
    return render_template("index.html", products=products, query=query)
```

**Characteristics:**
- 🖥️ Server-side rendering
- 🔄 Full page reload on search
- 🎨 Jinja2 templates
- 📦 HTML generated by Python

### Microservices: Client-Side Rendering

```html
<!-- In microservices/frontend/index.html -->
<form class="search" id="search-form">
  <input type="search" id="search-query">
  <button type="submit">Search</button>
</form>

<div class="grid" id="products-grid">
  <!-- JavaScript fills this dynamically -->
</div>

<script src="api.js"></script>
<script src="app.js"></script>
```

```javascript
// In microservices/frontend/app.js
async function loadProducts(query = '') {
    // API call to search service
    const products = await API.searchProducts(query);
    
    // Build HTML in JavaScript
    grid.innerHTML = products.map(product => `
        <div class="card">
            <h3>${escapeHtml(product.name)}</h3>
            <p>${escapeHtml(product.description)}</p>
            <form class="add-form" data-product-id="${product.id}">
                <button type="submit">Add to cart</button>
            </form>
        </div>
    `).join('');
    
    // Attach event listeners
    grid.querySelectorAll('.add-form').forEach(form => {
        form.addEventListener('submit', handleAddToCart);
    });
}

async function handleAddToCart(e) {
    e.preventDefault();
    const productId = parseInt(e.target.dataset.productId);
    // API call to cart service
    await API.addToCart(productId, 1);
    showFlash('Added to cart!', 'success');
}
```

**Characteristics:**
- 💻 Client-side rendering
- ⚡ No page reload (SPA behavior)
- 🌐 Makes API calls to backend services
- 📱 Can be a Progressive Web App

---

## 4. API Endpoints

### Monolith: Internal + External APIs

```python
# In monolith/app.py
# Web UI routes (HTML)
@app.get("/")
def index():
    return render_template("index.html", ...)

@app.post("/cart/add")
def cart_add():
    product, qty = add_to_cart(...)  # Internal function
    flash(f'Added "{product["name"]}"')
    return redirect(request.referrer)

# JSON API routes (for curl/external clients)
@app.get("/api/products")
def api_products():
    return jsonify(search_products(...))

@app.post("/api/cart/items")
def api_cart_add():
    add_to_cart(...)  # Same function as web UI
    return jsonify(cart_summary()), 201
```

**Characteristics:**
- 🎭 Dual interface: HTML and JSON
- 🔗 Shared business logic
- 📍 All routes in one file

### Microservices: Pure REST APIs

```python
# In microservices/search-service/app.py
@app.get("/api/products")
def api_products():
    """Pure JSON API - no HTML rendering."""
    return jsonify(search_products(
        request.args.get("q"),
        request.args.get("category")
    ))

@app.get("/api/products/<int:product_id>")
def api_product(product_id):
    product = get_product(product_id)
    if product is None:
        abort(404)
    return jsonify(product)

@app.get("/health")
def health():
    """Health check for load balancers."""
    return jsonify(status="ok", service="search-service")
```

```python
# In microservices/cart-service/app.py
@app.post("/api/cart/<cart_id>/items")
def api_add_to_cart(cart_id):
    """Pure JSON API - no sessions or cookies."""
    data = request.get_json()
    try:
        add_to_cart(cart_id, data.get("product_id"), data.get("quantity", 1))
    except CartError as e:
        return jsonify(error=str(e)), 400
    return jsonify(cart_summary(cart_id)), 201

@app.get("/health")
def health():
    return jsonify(status="ok", service="cart-service")
```

**Characteristics:**
- 🔌 API-first design
- 📊 JSON only
- 🏥 Health check endpoints
- 🌐 CORS enabled
- 🎯 Single responsibility

---

## 5. Configuration & Deployment

### Monolith: Single Configuration

```python
# In monolith/app.py
app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

# All paths relative to this file
BASE_DIR = Path(__file__).resolve().parent
PRODUCTS_FILE = BASE_DIR / "data" / "products.json"

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="127.0.0.1", port=port)
```

**Deployment:**
```bash
# Single command to start everything
python app.py
```

### Microservices: Multiple Configurations

```python
# In microservices/search-service/app.py
app = Flask(__name__)
CORS(app)  # Enable CORS for browser access

BASE_DIR = Path(__file__).resolve().parent
PRODUCTS_FILE = BASE_DIR / "data" / "products.json"

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(host="0.0.0.0", port=port)  # Note: 0.0.0.0 not 127.0.0.1
```

```python
# In microservices/cart-service/app.py
app = Flask(__name__)
CORS(app)

# Configuration for calling other services
SEARCH_SERVICE_URL = os.environ.get("SEARCH_SERVICE_URL", "http://localhost:5001")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5002))
    app.run(host="0.0.0.0", port=port)
```

```javascript
// In microservices/frontend/config.js
const CONFIG = {
    SEARCH_SERVICE_URL: 'http://localhost:5001',
    CART_SERVICE_URL: 'http://localhost:5002',
};
```

**Deployment:**
```bash
# Terminal 1
cd search-service && python app.py

# Terminal 2
cd cart-service && python app.py

# Terminal 3
cd frontend && python -m http.server 8000
```

Or use the script:
```bash
./start-all.sh  # Starts all three services
```

---

## 6. Error Handling

### Monolith: Simple Try/Catch

```python
# In monolith/app.py
@app.post("/cart/add")
def cart_add():
    try:
        product, qty = add_to_cart(
            request.form.get("product_id", type=int),
            request.form.get("quantity", 1),
        )
        flash(f'Added "{product["name"]}"', "success")
    except CartError as e:
        flash(str(e), "error")
    return redirect(request.referrer or url_for("index"))
```

**Characteristics:**
- ✅ Simple error handling
- 🎯 All exceptions in-process
- 🔄 Easy to rollback transactions

### Microservices: Network-Aware Error Handling

```python
# In microservices/cart-service/app.py
def get_product_from_search_service(product_id):
    try:
        response = requests.get(
            f"{SEARCH_SERVICE_URL}/api/products/{product_id}",
            timeout=5  # Must handle timeouts
        )
        if response.status_code == 404:
            return None
        response.raise_for_status()
        return response.json()
    except requests.Timeout:
        raise CartError("Search service timed out")
    except requests.ConnectionError:
        raise CartError("Could not connect to search service")
    except requests.RequestException as e:
        raise CartError(f"Search service error: {e}")

@app.post("/api/cart/<cart_id>/items")
def api_add_to_cart(cart_id):
    try:
        add_to_cart(cart_id, data.get("product_id"), data.get("quantity", 1))
    except CartError as e:
        return jsonify(error=str(e)), 400  # Clear error response
    return jsonify(cart_summary(cart_id)), 201
```

```javascript
// In microservices/frontend/api.js
async addToCart(productId, quantity = 1) {
    try {
        const response = await fetch(url, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ product_id: productId, quantity })
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Failed to add to cart');
        }
        
        return response.json();
    } catch (err) {
        // Could be network error, timeout, or service error
        throw err;
    }
}
```

**Characteristics:**
- 🌐 Network-aware errors
- ⏱️ Timeout handling
- 🔄 Retry logic needed (not shown)
- 🛡️ Circuit breakers needed (not shown)
- 📊 Partial failures possible

---

## Summary Table

| Aspect | Monolith | Microservices |
|--------|----------|---------------|
| **Communication** | `get_product(id)` | `requests.get(url)` |
| **State** | Shared dictionary | Service-owned |
| **UI** | Server templates | Client JS |
| **APIs** | Optional (HTML+JSON) | Required (JSON only) |
| **Config** | Single file | Multiple configs |
| **Deployment** | One command | Multiple commands |
| **Errors** | Simple try/catch | Network-aware |
| **Scaling** | Scale entire app | Scale per service |
| **Complexity** | Lower | Higher |
| **Latency** | Microseconds | Milliseconds |
| **Independence** | Tightly coupled | Loosely coupled |

## Key Takeaway

The fundamental shift from monolith to microservices is:

**Function Call → Network Call**

Everything else (complexity, deployment, scaling, errors) flows from this change.
