# ShopMicro - Microservices Architecture

This is a microservices version of the ShopMono monolithic application, demonstrating how to break down a monolithic application into independent services.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                        FRONTEND                              │
│              (HTML, CSS, JavaScript)                        │
│                   Port: 8000                                │
└─────────────┬─────────────────────────┬─────────────────────┘
              │                         │
              │ HTTP                    │ HTTP
              ▼                         ▼
    ┌─────────────────┐       ┌─────────────────┐
    │ SEARCH SERVICE  │       │  CART SERVICE   │
    │   (Flask API)   │◄──────│   (Flask API)   │
    │   Port: 5001    │ HTTP  │   Port: 5002    │
    │                 │       │                 │
    │ - Products DB   │       │ - Cart state    │
    │ - Search logic  │       │ - Add/Remove    │
    └─────────────────┘       └─────────────────┘
```

## Key Differences from Monolith

### Monolith (single process)
- Everything runs in one Flask application
- Direct Python function calls between modules
- Shared memory and state
- Single deployment unit
- One failure takes down everything
- Scales as a single unit

### Microservices (multiple processes)
- Each service runs independently
- HTTP/REST API calls between services
- Each service has its own state
- Independent deployment of each service
- Failures isolated to one service
- Scale services independently based on load

## Services

### 1. Frontend (Static HTML/JS/CSS)
Pure client-side application that makes API calls to backend services.

**Location:** `frontend/`
**Port:** 8000 (via simple HTTP server)

### 2. Search Service
Owns product data and handles all search/catalogue operations.

**Location:** `search-service/`
**Port:** 5001
**API Endpoints:**
- `GET /api/products` - Search/list products
- `GET /api/products/{id}` - Get single product
- `GET /api/categories` - Get all categories
- `GET /health` - Health check

### 3. Cart Service
Manages shopping cart state and operations.

**Location:** `cart-service/`
**Port:** 5002
**API Endpoints:**
- `GET /api/cart/{cart_id}` - Get cart contents
- `POST /api/cart/{cart_id}/items` - Add item to cart
- `PATCH /api/cart/{cart_id}/items/{product_id}` - Update quantity
- `DELETE /api/cart/{cart_id}/items/{product_id}` - Remove item
- `GET /health` - Health check

**Note:** Cart service calls search service to validate products and get pricing.

## Running the Application

### Prerequisites
- Python 3.8+
- pip

### Option 1: Run All Services Manually

**Terminal 1 - Search Service:**
```bash
cd search-service
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

**Terminal 2 - Cart Service:**
```bash
cd cart-service
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

**Terminal 3 - Frontend:**
```bash
cd frontend
python3 -m http.server 8000
```

**Access the application:**
Open your browser to http://localhost:8000

### Option 2: Quick Start Script

Create a script to start all services (see `start-all.sh` example below).

## Configuration

Service URLs are configured in `frontend/config.js`:
```javascript
const CONFIG = {
  SEARCH_SERVICE_URL: 'http://localhost:5001',
  CART_SERVICE_URL: 'http://localhost:5002',
};
```

For production, these would be:
- Environment-specific configuration
- Service discovery (Consul, Eureka)
- API Gateway
- Load balancer URLs

## Teaching Points

### Benefits of Microservices
1. **Independent deployment** - Update cart without touching search
2. **Technology flexibility** - Could write cart service in Go, Node.js, etc.
3. **Independent scaling** - Scale cart service separately if it's under heavy load
4. **Fault isolation** - If cart service crashes, search still works
5. **Team autonomy** - Different teams can own different services

### Challenges Introduced
1. **Network latency** - Function calls become network calls
2. **Distributed debugging** - Harder to trace issues across services
3. **Data consistency** - No shared database transactions
4. **Service discovery** - Services need to find each other
5. **Increased complexity** - More moving parts, deployment coordination
6. **Testing complexity** - Need to test service interactions

### DevSecOps Considerations
1. **CI/CD** - Each service needs its own pipeline
2. **Monitoring** - Distributed tracing (Jaeger, Zipkin)
3. **Logging** - Centralized logging (ELK, CloudWatch)
4. **Security** - Service-to-service authentication, API gateway
5. **Deployment** - Container orchestration (Kubernetes, ECS)
6. **Configuration** - Centralized config management

## Production Enhancements

For a production microservices architecture, you would add:

1. **API Gateway** - Single entry point, authentication, rate limiting
2. **Service Mesh** - Istio, Linkerd for service-to-service communication
3. **Message Queue** - RabbitMQ, Kafka for async communication
4. **Shared Data Store** - Redis, PostgreSQL instead of in-memory storage
5. **Service Registry** - Consul, Eureka for service discovery
6. **Circuit Breakers** - Prevent cascade failures
7. **Distributed Tracing** - Track requests across services
8. **Health Checks** - Kubernetes liveness/readiness probes
9. **Secrets Management** - Vault, AWS Secrets Manager
10. **Container Orchestration** - Kubernetes, Docker Swarm

## Comparison

| Aspect | Monolith | Microservices |
|--------|----------|---------------|
| Deployment | Single unit | Multiple independent units |
| Scaling | Scale entire app | Scale services independently |
| Technology | One stack | Different stacks per service |
| Communication | Function calls | Network/HTTP |
| Data | Shared database | Service-owned data |
| Development | Single codebase | Multiple codebases |
| Testing | Integration tests | Service + contract tests |
| Complexity | Lower | Higher |
