# Architecture Comparison: Monolith vs Microservices

This document compares the monolithic and microservices architectures of the ShopMono/ShopMicro application.

## Table of Contents
1. [Architecture Overview](#architecture-overview)
2. [Key Differences](#key-differences)
3. [Communication Patterns](#communication-patterns)
4. [Data Management](#data-management)
5. [Deployment](#deployment)
6. [Scaling](#scaling)
7. [Failure Modes](#failure-modes)
8. [Development Workflow](#development-workflow)
9. [When to Use Each](#when-to-use-each)

## Architecture Overview

### Monolith Architecture

```
┌─────────────────────────────────────────────────────────┐
│              ShopMono (Single Flask App)                 │
│                     Port: 5000                           │
│                                                          │
│  ┌────────────────────────────────────────────────┐    │
│  │            Web UI (Templates)                   │    │
│  └────────────────────────────────────────────────┘    │
│                          │                               │
│  ┌────────────────────────────────────────────────┐    │
│  │               Flask Routes                      │    │
│  └────────────┬──────────────┬──────────────┬─────┘    │
│               │              │              │            │
│  ┌────────────▼─────┐  ┌────▼──────┐  ┌───▼──────┐   │
│  │  Catalogue       │  │  Search   │  │  Cart    │   │
│  │  Functions       │  │  Functions│  │  Functions│   │
│  └────────┬─────────┘  └───────────┘  └────┬─────┘   │
│           │                                  │          │
│  ┌────────▼─────────┐          ┌───────────▼──────┐  │
│  │  products.json   │          │  In-memory Dict  │  │
│  └──────────────────┘          └──────────────────┘  │
└─────────────────────────────────────────────────────────┘

All communication happens via function calls within the same process.
```

### Microservices Architecture

```
┌─────────────────────────────────────────────────────────┐
│              Frontend (Static HTML/JS/CSS)               │
│                     Port: 8000                           │
│                 (Runs in Browser)                        │
└──────────────────┬──────────────────┬───────────────────┘
                   │                  │
                   │ HTTP/REST        │ HTTP/REST
                   │                  │
        ┌──────────▼──────────┐  ┌───▼──────────────────┐
        │  Search Service     │  │   Cart Service       │
        │  (Flask App)        │  │   (Flask App)        │
        │  Port: 5001         │◄─┤   Port: 5002         │
        │                     │  │                      │
        │  ┌───────────────┐ │  │  ┌────────────────┐ │
        │  │ Search Logic  │ │  │  │  Cart Logic    │ │
        │  └───────┬───────┘ │  │  └────────┬───────┘ │
        │          │          │  │           │          │
        │  ┌───────▼───────┐ │  │  ┌────────▼───────┐ │
        │  │products.json  │ │  │  │ In-memory Dict │ │
        │  └───────────────┘ │  │  └────────────────┘ │
        └────────────────────┘  └────────────────────┘

Services communicate over HTTP. Each runs in its own process.
```

## Key Differences

| Aspect | Monolith | Microservices |
|--------|----------|---------------|
| **Processes** | 1 | 3+ (frontend, search, cart) |
| **Deployment** | Single unit | Independent units |
| **Communication** | Function calls | HTTP/REST APIs |
| **Language** | Must be same | Can differ per service |
| **Shared State** | Direct memory access | Network calls |
| **Code Organization** | Modules in one repo | Separate repos possible |
| **Build/Deploy** | One pipeline | Multiple pipelines |
| **Team Structure** | Shared codebase | Service ownership |

## Communication Patterns

### Monolith: Direct Function Calls

**Example from `monolith/app.py`:**
```python
def add_to_cart(product_id, quantity=1):
    # Direct function call - no network overhead
    product = get_product(product_id)  # ← Local function call
    if product is None:
        raise CartError("That product doesn't exist.")
    # ... rest of logic
```

**Characteristics:**
- ✅ Fast (no network latency)
- ✅ Simple (no serialization, authentication, retries)
- ✅ Atomic (can use database transactions)
- ❌ Tight coupling
- ❌ Can't scale independently

### Microservices: HTTP/REST APIs

**Cart Service calling Search Service:**
```python
def get_product_from_search_service(product_id):
    # Network call to another service
    response = requests.get(
        f"{SEARCH_SERVICE_URL}/api/products/{product_id}",
        timeout=5
    )
    return response.json()

def add_to_cart(cart_id, product_id, quantity=1):
    # Network call replaces function call
    product = get_product_from_search_service(product_id)
    if product is None:
        raise CartError("That product doesn't exist.")
    # ... rest of logic
```

**Characteristics:**
- ✅ Loose coupling
- ✅ Language agnostic
- ✅ Independent deployment
- ✅ Can scale independently
- ❌ Network latency
- ❌ Requires retry logic, timeouts, circuit breakers
- ❌ Distributed transactions are complex

## Data Management

### Monolith: Shared Database

```
┌─────────────────────────────────────┐
│          Monolith                    │
│                                      │
│  Catalogue ──┐                      │
│              ├──► Shared Memory      │
│  Search   ───┤      (or DB)         │
│              │                       │
│  Cart     ───┘                       │
└─────────────────────────────────────┘
```

**Benefits:**
- Easy to maintain data consistency
- ACID transactions across all data
- Simple to query across entities
- No data duplication

**Challenges:**
- Schema changes affect entire app
- Database becomes a bottleneck
- Hard to scale different data types differently

### Microservices: Database per Service

```
┌──────────────────┐    ┌──────────────────┐
│ Search Service   │    │  Cart Service    │
│                  │    │                  │
│  ┌────────────┐ │    │  ┌────────────┐ │
│  │ Products   │ │    │  │  Carts     │ │
│  │ Database   │ │    │  │  Database  │ │
│  └────────────┘ │    │  └────────────┘ │
└──────────────────┘    └──────────────────┘
```

**Benefits:**
- Each service owns its data
- Can choose different DB types (SQL vs NoSQL)
- Scale databases independently
- Schema changes are isolated

**Challenges:**
- No cross-service transactions
- Data consistency is eventual
- Duplication for performance
- Complex queries span services

## Deployment

### Monolith Deployment

```bash
# Single deployment unit
cd monolith
source venv/bin/activate
python app.py
```

**Production:**
```bash
# Build once
docker build -t shop-monolith .

# Deploy to single service
docker run -p 5000:5000 shop-monolith
```

**Characteristics:**
- ✅ Simple deployment
- ✅ One artifact to manage
- ✅ Easier to debug
- ❌ All-or-nothing deployment
- ❌ Small change requires full redeploy
- ❌ Longer deployment times

### Microservices Deployment

```bash
# Start each service independently
./microservices/start-all.sh
```

**Production (Kubernetes example):**
```bash
# Build and deploy each service independently
kubectl apply -f search-service-deployment.yaml
kubectl apply -f cart-service-deployment.yaml
kubectl apply -f frontend-deployment.yaml
```

**Characteristics:**
- ✅ Independent deployments
- ✅ Fast deployments (only changed services)
- ✅ Canary/blue-green per service
- ✅ Rollback individual services
- ❌ More complex orchestration
- ❌ Versioning between services
- ❌ Requires container orchestration

## Scaling

### Monolith Scaling

**Vertical Scaling:**
```
Before: 2 CPU, 4GB RAM
After:  8 CPU, 16GB RAM
```

**Horizontal Scaling:**
```
┌─────────────┐
│ Load        │
│ Balancer    │
└──────┬──────┘
       │
   ┌───┴───┬───────────┬───────────┐
   │       │           │           │
┌──▼──┐ ┌──▼──┐  ┌────▼───┐  ┌────▼───┐
│ App │ │ App │  │  App   │  │  App   │
│ #1  │ │ #2  │  │  #3    │  │  #4    │
└─────┘ └─────┘  └────────┘  └────────┘

Problem: In-memory cart state not shared!
```

**Challenges:**
- Must scale entire application
- In-memory state prevents true horizontal scaling
- Need sticky sessions or external session store
- Waste resources (scaling cart scales search too)

### Microservices Scaling

**Scale services independently based on load:**

```
Search Service (high read traffic):
┌──────────┐
│ Load     │
│ Balancer │
└────┬─────┘
     │
   ┌─┴─┬─────┬─────┬─────┐
   │   │     │     │     │
  S1  S2   S3   S4   S5

Cart Service (moderate write traffic):
┌──────────┐
│ Load     │
│ Balancer │
└────┬─────┘
     │
   ┌─┴─┬─────┐
   │   │     │
  C1  C2   C3
```

**Benefits:**
- Scale based on actual load
- Cost-effective (don't over-provision)
- Performance optimization per service

**Example Kubernetes HPA:**
```yaml
# Scale search service based on CPU
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: search-service
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: search-service
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

## Failure Modes

### Monolith Failures

**Single point of failure:**
```
Bug in cart logic → Entire app crashes → Search also down
```

**Example scenarios:**
1. Memory leak in cart → OOM → Everything down
2. CPU-heavy search → Slows cart too
3. Exception in one module → Can crash entire app
4. Database lock → Blocks all features

**Mitigation:**
- Good error handling
- Resource limits
- Health checks
- Multiple instances with load balancer

### Microservices Failures

**Isolated failures:**
```
Cart service crashes → Search still works
                     → Frontend shows error for cart only
```

**Example scenarios:**
1. Cart service down → Users can still browse/search
2. Search service slow → Cart operations unaffected
3. Frontend deployment → Backend unaffected

**Challenges:**
- Partial failures are complex
- Need retry logic
- Need circuit breakers
- Need graceful degradation

**Example Circuit Breaker:**
```python
from pybreaker import CircuitBreaker

search_breaker = CircuitBreaker(fail_max=5, timeout_duration=60)

@search_breaker
def get_product_from_search_service(product_id):
    try:
        response = requests.get(f"{SEARCH_URL}/api/products/{product_id}")
        return response.json()
    except CircuitBreakerError:
        # Fallback: return cached data or error
        return get_cached_product(product_id)
```

## Development Workflow

### Monolith Development

**Setup:**
```bash
git clone repo
cd monolith
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
# Everything running!
```

**Changes:**
1. Edit code in `app.py`
2. Restart Flask
3. Test locally
4. Commit, push, deploy

**Team workflow:**
- Everyone works in same codebase
- Easy to coordinate changes
- Merge conflicts more common
- One CI/CD pipeline

### Microservices Development

**Setup:**
```bash
git clone search-service-repo
git clone cart-service-repo
git clone frontend-repo

# Terminal 1
cd search-service && ./run.sh

# Terminal 2
cd cart-service && ./run.sh

# Terminal 3
cd frontend && ./run.sh
```

**Changes:**
1. Identify which service needs changes
2. Edit service code
3. Restart only that service
4. Test integration with other services
5. Deploy only changed service

**Team workflow:**
- Teams own specific services
- Independent development cycles
- Need API contracts
- Multiple CI/CD pipelines
- Service versioning

## When to Use Each

### Use Monolith When:

✅ **Team is small** (< 10 developers)
- Coordination overhead low
- Shared knowledge easy

✅ **Domain is unclear**
- Still figuring out boundaries
- Requirements changing rapidly

✅ **Starting a new product**
- MVP needs fast iteration
- Don't know scale requirements

✅ **Simple application**
- Limited features
- Low traffic
- Simple data model

✅ **Limited DevOps maturity**
- No container orchestration
- Simple deployment pipeline

### Use Microservices When:

✅ **Large team** (> 10 developers)
- Multiple teams
- Need autonomy
- Parallel development

✅ **Clear bounded contexts**
- Well-defined domain boundaries
- Stable requirements
- Independent business capabilities

✅ **Different scaling needs**
- Some features high traffic
- Some features resource-intensive
- Need cost optimization

✅ **Different technologies needed**
- ML service in Python
- Real-time service in Go
- Legacy system in Java

✅ **Strong DevOps culture**
- Kubernetes/container orchestration
- Automated CI/CD
- Monitoring and observability

## Migration Path

### From Monolith to Microservices

**Strangler Fig Pattern:**

```
Step 1: Identify bounded context
        ┌─────────────────┐
        │   Monolith      │
        │  ┌───────────┐  │
        │  │  Search   │  │ ← Extract this
        │  └───────────┘  │
        └─────────────────┘

Step 2: Extract to new service
        ┌─────────────────┐    ┌────────────┐
        │   Monolith      │───→│  Search    │
        │  (uses API)     │    │  Service   │
        └─────────────────┘    └────────────┘

Step 3: Deprecate old code
        ┌─────────────────┐    ┌────────────┐
        │   Monolith      │    │  Search    │
        │  (search code   │    │  Service   │
        │   removed)      │    │  (owns it) │
        └─────────────────┘    └────────────┘
```

**Key principles:**
1. Extract one service at a time
2. Keep both running during migration
3. Gradually shift traffic
4. Remove old code when confident
5. Don't rewrite everything at once

## Summary

Both architectures have their place:

- **Monoliths are not bad** - They're simpler, easier to develop, and perfect for many use cases
- **Microservices are not magic** - They add complexity and require mature DevOps practices
- **Choose based on context** - Team size, domain clarity, scale requirements, and organizational maturity

The best architecture is the one that matches your team's capabilities and business needs.
