# Search Service - Product Catalogue & Search

Flask-based microservice that owns product data and handles all search/catalogue operations.

## Overview

The search service is responsible for:
- Storing and managing product data
- Providing product search functionality
- Serving product details
- Managing product categories

## Running

```bash
cd search-service
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

The service will start on http://localhost:5001

## API Endpoints

### GET /api/products
Search or list all products.

**Query Parameters:**
- `q` - Search query (searches name, description, category)
- `category` - Filter by category

**Example:**
```bash
curl "http://localhost:5001/api/products?q=keyboard&category=Electronics"
```

**Response:**
```json
[
  {
    "id": 1,
    "name": "Mechanical Keyboard",
    "description": "Tenkeyless keyboard with tactile brown switches",
    "category": "Electronics",
    "price": 129.95,
    "stock": 15
  }
]
```

### GET /api/products/{id}
Get a single product by ID.

**Example:**
```bash
curl http://localhost:5001/api/products/1
```

**Response:**
```json
{
  "id": 1,
  "name": "Mechanical Keyboard",
  "description": "Tenkeyless keyboard with tactile brown switches",
  "category": "Electronics",
  "price": 129.95,
  "stock": 15
}
```

### GET /api/categories
Get all available categories.

**Example:**
```bash
curl http://localhost:5001/api/categories
```

**Response:**
```json
["Apparel", "Books", "Electronics", "Home Office"]
```

### GET /health
Health check endpoint.

**Example:**
```bash
curl http://localhost:5001/health
```

**Response:**
```json
{
  "status": "ok",
  "service": "search-service"
}
```

## Data Storage

Products are stored in `data/products.json`. In production, this would be:
- PostgreSQL/MySQL for relational data
- Elasticsearch for advanced search
- MongoDB for flexible schema
- DynamoDB for serverless

## Configuration

| Environment Variable | Default | Description |
|---------------------|---------|-------------|
| PORT | 5001 | Port to listen on |
| FLASK_DEBUG | 0 | Enable debug mode (1=on, 0=off) |

## Service Dependencies

**None** - This is a standalone service with no dependencies on other microservices.

## Scaling Considerations

This service is **stateless** and can be easily scaled:
- Run multiple instances behind a load balancer
- Each instance reads from the same database
- No shared in-memory state
- Safe for horizontal scaling

## Production Enhancements

1. **Database** - Replace JSON file with proper database
2. **Caching** - Add Redis for frequently accessed products
3. **Search** - Use Elasticsearch for advanced search features
4. **Pagination** - Add pagination for large product catalogs
5. **Filtering** - More advanced filters (price range, ratings, etc.)
6. **Authentication** - Secure admin endpoints for product management
7. **Rate Limiting** - Prevent abuse
8. **Metrics** - Export Prometheus metrics
9. **Logging** - Structured logging (JSON format)
10. **OpenAPI** - Add Swagger/OpenAPI documentation

## Testing

```bash
# Install test dependencies
pip install pytest pytest-flask

# Run tests
pytest tests/
```

Example test:
```python
def test_search_products():
    response = client.get('/api/products?q=keyboard')
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) > 0
    assert 'keyboard' in data[0]['name'].lower()
```

## Monitoring

Health check endpoint can be used by:
- Kubernetes liveness/readiness probes
- Load balancer health checks
- Monitoring systems (Prometheus, Datadog)

Example Kubernetes probe:
```yaml
livenessProbe:
  httpGet:
    path: /health
    port: 5001
  initialDelaySeconds: 10
  periodSeconds: 30
```
