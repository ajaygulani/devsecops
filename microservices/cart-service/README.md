# Cart Service - Shopping Cart Management

Flask-based microservice that manages shopping cart operations.

## Overview

The cart service is responsible for:
- Managing cart state for multiple users
- Adding/updating/removing items
- Validating product availability and stock
- Calculating cart totals

## Running

```bash
cd cart-service
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

The service will start on http://localhost:5002

## API Endpoints

### GET /api/cart/{cart_id}
Get cart contents and summary.

**Example:**
```bash
curl http://localhost:5002/api/cart/my-cart-123
```

**Response:**
```json
{
  "items": [
    {
      "product_id": 1,
      "name": "Mechanical Keyboard",
      "unit_price": 129.95,
      "quantity": 2,
      "line_total": 259.90,
      "stock": 15
    }
  ],
  "item_count": 2,
  "total": 259.90
}
```

### POST /api/cart/{cart_id}/items
Add an item to the cart.

**Request Body:**
```json
{
  "product_id": 1,
  "quantity": 2
}
```

**Example:**
```bash
curl -X POST http://localhost:5002/api/cart/my-cart-123/items \
  -H "Content-Type: application/json" \
  -d '{"product_id": 1, "quantity": 2}'
```

**Response:** Cart summary (same as GET /api/cart)

### PATCH /api/cart/{cart_id}/items/{product_id}
Update item quantity.

**Request Body:**
```json
{
  "quantity": 3
}
```

**Example:**
```bash
curl -X PATCH http://localhost:5002/api/cart/my-cart-123/items/1 \
  -H "Content-Type: application/json" \
  -d '{"quantity": 3}'
```

**Note:** Setting quantity to 0 removes the item.

### DELETE /api/cart/{cart_id}/items/{product_id}
Remove an item from the cart.

**Example:**
```bash
curl -X DELETE http://localhost:5002/api/cart/my-cart-123/items/1
```

### GET /health
Health check endpoint.

**Example:**
```bash
curl http://localhost:5002/health
```

**Response:**
```json
{
  "status": "ok",
  "service": "cart-service"
}
```

## Service-to-Service Communication

The cart service **calls the search service** to:
1. Validate that products exist
2. Get current pricing
3. Check stock availability

```python
def get_product_from_search_service(product_id):
    response = requests.get(
        f"{SEARCH_SERVICE_URL}/api/products/{product_id}",
        timeout=5
    )
    return response.json()
```

This is a **key microservices pattern**: services communicate over HTTP instead of direct function calls.

## Configuration

| Environment Variable | Default | Description |
|---------------------|---------|-------------|
| PORT | 5002 | Port to listen on |
| FLASK_DEBUG | 0 | Enable debug mode |
| SEARCH_SERVICE_URL | http://localhost:5001 | Search service endpoint |

## Service Dependencies

**Depends on:** Search Service (for product validation and pricing)

If the search service is down, cart operations will fail. In production, you would:
- Add circuit breakers (e.g., using `pybreaker`)
- Implement retry logic
- Cache product data
- Provide fallback responses

## Data Storage

Currently uses **in-memory storage** (Python dictionary). This means:
- ✅ Fast and simple for demos
- ❌ Data lost on restart
- ❌ Cannot scale horizontally (each instance has its own state)

For production, use:
- **Redis** - Fast in-memory data store with persistence
- **DynamoDB** - Serverless NoSQL database
- **PostgreSQL** - Relational database with JSONB for cart data
- **MongoDB** - Document database

Example Redis implementation:
```python
import redis
r = redis.Redis(host='localhost', port=6379)

def get_cart(cart_id):
    cart = r.hgetall(f"cart:{cart_id}")
    return {int(k): int(v) for k, v in cart.items()}

def add_to_cart(cart_id, product_id, quantity):
    r.hincrby(f"cart:{cart_id}", product_id, quantity)
```

## Resilience Patterns

### Circuit Breaker
Prevent cascading failures when search service is down:

```python
from pybreaker import CircuitBreaker

search_breaker = CircuitBreaker(fail_max=5, timeout_duration=60)

@search_breaker
def get_product_from_search_service(product_id):
    # ... make request
```

### Retry with Backoff
Retry failed requests with exponential backoff:

```python
from tenacity import retry, wait_exponential, stop_after_attempt

@retry(wait=wait_exponential(min=1, max=10), stop=stop_after_attempt(3))
def get_product_from_search_service(product_id):
    # ... make request
```

### Caching
Cache product data to reduce calls to search service:

```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def get_product_from_search_service(product_id):
    # ... make request
```

## Scaling Considerations

**Current limitations:**
- In-memory state prevents horizontal scaling
- Multiple instances would have separate cart states

**Production solutions:**
1. Use Redis for shared cart state
2. Use sticky sessions (session affinity) in load balancer
3. Use distributed cache (Memcached, Redis Cluster)
4. Use database with proper indexing

## Production Enhancements

1. **Persistent Storage** - Redis, DynamoDB, PostgreSQL
2. **Service Discovery** - Consul, Eureka instead of hardcoded URLs
3. **Authentication** - Validate cart ownership
4. **Rate Limiting** - Prevent abuse
5. **Metrics** - Prometheus metrics for monitoring
6. **Tracing** - Distributed tracing to track requests across services
7. **Event Sourcing** - Publish cart events for analytics
8. **Idempotency** - Handle duplicate requests safely
9. **Cart Expiration** - Clean up old abandoned carts
10. **Inventory Reservation** - Lock items in cart temporarily

## Testing

```bash
# Install test dependencies
pip install pytest pytest-flask requests-mock

# Run tests
pytest tests/
```

Example test with mocked search service:
```python
def test_add_to_cart(requests_mock):
    # Mock the search service response
    requests_mock.get(
        'http://localhost:5001/api/products/1',
        json={"id": 1, "name": "Test", "price": 10.0, "stock": 5}
    )
    
    response = client.post('/api/cart/test-cart/items',
        json={"product_id": 1, "quantity": 2}
    )
    assert response.status_code == 201
```

## Monitoring

Track these metrics:
- Cart operations per second
- Average cart value
- Response time to search service
- Failed requests (4xx, 5xx)
- Cart abandonment rate

Example Prometheus metrics:
```python
from prometheus_flask_exporter import PrometheusMetrics

metrics = PrometheusMetrics(app)

@app.post("/api/cart/<cart_id>/items")
@metrics.histogram('cart_add_duration_seconds', 'Time to add item to cart')
def api_add_to_cart(cart_id):
    # ...
```
