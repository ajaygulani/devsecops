# Teaching Notes: Monolith to Microservices

## Overview

This demo application illustrates the transition from a monolithic architecture to microservices. It's designed for DevSecOps training, showing practical architectural differences, deployment patterns, and operational concerns.

## Learning Objectives

By the end of this demonstration, students should understand:

1. **What defines a monolith vs microservices**
2. **Communication patterns** (function calls vs HTTP)
3. **Service boundaries** and bounded contexts
4. **Trade-offs** between architectures
5. **Deployment differences**
6. **Scaling strategies**
7. **Failure modes** and resilience

## Demo Structure (90 minutes)

### Part 1: Monolith Introduction (20 minutes)

**Show the code:**
1. Open `monolith/app.py`
2. Walk through the structure:
   ```python
   # Point out everything is in ONE file
   # - Catalogue functions (load_products, get_product)
   # - Search functions (search_products)
   # - Cart functions (add_to_cart, cart_summary)
   # - Web routes
   # - API routes
   ```

3. **Key teaching points:**
   - Everything runs in a single Python process
   - Direct function calls: `product = get_product(product_id)`
   - Shared memory: `CARTS = {}` dictionary accessible everywhere
   - One deployment unit
   - Single health check endpoint

**Run the monolith:**
```bash
cd monolith
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

**Show it working:**
- Browse to http://localhost:5000
- Search for products
- Add items to cart
- View cart

**Discuss:**
- Simple to run (one command!)
- Fast (no network calls)
- Easy to debug (one process)
- BUT: Everything coupled together

### Part 2: Scaling the Monolith (10 minutes)

**Question to class:** "What if search gets 10x more traffic than cart?"

**Discussion points:**
1. Must scale entire application
2. In-memory cart state problem:
   ```python
   CARTS = {}  # This is in-memory!
   # Multiple instances = separate memory = lost carts
   ```
3. Need sticky sessions or external session store
4. Scaling cart means scaling search too (wasteful)

**Draw on whiteboard:**
```
Load Balancer
     |
  ---|---|---|---
  |   |   |   |
 App App App App
 (all identical - can't scale just one part)
```

### Part 3: Microservices Introduction (25 minutes)

**Show the architecture:**
1. Open `microservices/` directory structure
2. Explain three separate applications:
   - **Frontend**: HTML/CSS/JS (static files)
   - **Search Service**: Python Flask API
   - **Cart Service**: Python Flask API

**Compare the code:**

**Monolith (function call):**
```python
# In monolith/app.py
def add_to_cart(product_id, quantity=1):
    product = get_product(product_id)  # ← Direct function call
    # ...
```

**Microservices (HTTP call):**
```python
# In microservices/cart-service/app.py
def add_to_cart(cart_id, product_id, quantity=1):
    # Network call to search service!
    product = get_product_from_search_service(product_id)
    # ...

def get_product_from_search_service(product_id):
    response = requests.get(
        f"{SEARCH_SERVICE_URL}/api/products/{product_id}"
    )
    return response.json()
```

**Key teaching points:**
- Function call → HTTP request
- Same process → Different processes
- Milliseconds → Network latency
- Simple error handling → Timeouts, retries, circuit breakers

### Part 4: Running Microservices (15 minutes)

**Start all services:**
```bash
cd microservices
./start-all.sh
```

**Show three processes running:**
- Terminal 1: Search service (port 5001)
- Terminal 2: Cart service (port 5002)
- Terminal 3: Frontend (port 8000)

**Browse to http://localhost:8000**

**Open browser DevTools (Network tab):**
- Show requests going to different services
- Monolith: All requests to `localhost:5000`
- Microservices: 
  - Products: `localhost:5001/api/products`
  - Cart: `localhost:5002/api/cart`

**Demo service independence:**
1. Stop cart service:
   ```bash
   lsof -ti:5002 | xargs kill
   ```
2. Refresh frontend
3. **Point out:** Search still works! Cart shows error.
4. In monolith, if one part crashes, everything is down

### Part 5: Service Communication (10 minutes)

**Show the network calls:**

```bash
# Terminal 1: Watch search service logs
cd microservices/search-service
python app.py

# Terminal 2: Add item to cart
curl -X POST http://localhost:5002/api/cart/demo/items \
  -H "Content-Type: application/json" \
  -d '{"product_id": 1, "quantity": 2}'
```

**Point out in logs:**
- Cart service receives POST request
- Cart service makes GET request to search service
- Search service logs show incoming request
- Response flows back through cart to client

**Draw the flow:**
```
Client → Cart Service → Search Service
       ← (product data) ←
       ← (cart summary) ←
```

### Part 6: Benefits and Challenges (10 minutes)

**Benefits of Microservices:**

1. **Independent Deployment**
   ```bash
   # Update just the search service
   cd search-service
   # make changes
   git commit -m "Improve search algorithm"
   # deploy only search service
   # Cart and frontend unchanged!
   ```

2. **Independent Scaling**
   - Scale search to 10 instances (high read load)
   - Scale cart to 3 instances (moderate write load)
   - Cost-effective resource usage

3. **Technology Flexibility**
   - Could rewrite cart service in Go for performance
   - Could use Elasticsearch for search service
   - Each team chooses best tool

4. **Fault Isolation**
   - Cart crashes → Search still works
   - Search slow → Cart unaffected

**Challenges Introduced:**

1. **Network Latency**
   - Function call: microseconds
   - HTTP call: milliseconds
   - Multiple calls compound latency

2. **Partial Failures**
   - What if search service is down?
   - Need circuit breakers, retries, fallbacks
   
3. **Distributed Transactions**
   - No ACID transactions across services
   - Need eventual consistency patterns

4. **Testing Complexity**
   - Must test service interactions
   - Need contract tests
   - Integration tests more complex

5. **Operational Complexity**
   - Multiple deployments
   - Service discovery
   - Distributed logging and tracing
   - More infrastructure

### Part 7: When to Use Each (10 minutes)

**Start with Monolith:**
- ✅ New projects (MVP)
- ✅ Small teams (< 10 developers)
- ✅ Unclear requirements
- ✅ Limited DevOps capability

**Move to Microservices:**
- ✅ Large teams (> 10 developers)
- ✅ Clear bounded contexts
- ✅ Different scaling needs
- ✅ Mature DevOps practices

**Case Studies:**

1. **Amazon** - Started monolith, moved to microservices as they grew
2. **Netflix** - Microservices from early on (streaming has clear boundaries)
3. **Shopify** - Modular monolith (best of both worlds)

**Anti-pattern:** "Microservices for resume-driven development"
- Don't use microservices just because they're trendy
- Match architecture to team capabilities

## Hands-On Exercises

### Exercise 1: Add a Product (15 minutes)

**Task:** Add a new product to the catalogue

**Monolith:**
1. Edit `monolith/data/products.json`
2. Restart app
3. Done!

**Microservices:**
1. Edit `search-service/data/products.json`
2. Restart only search service
3. Cart and frontend keep running!

**Discussion:** Independent deployment in action

### Exercise 2: Simulate Failure (10 minutes)

**Task:** See how each architecture handles failures

**Monolith:**
1. Add intentional error in cart logic
2. Entire app becomes unstable
3. Can't even search products

**Microservices:**
1. Stop cart service
2. Search still works
3. Frontend shows graceful error for cart

**Discussion:** Fault isolation vs single point of failure

### Exercise 3: Monitor Service Calls (10 minutes)

**Task:** Use browser DevTools and curl to see service communication

```bash
# Call cart service (which calls search)
curl -v http://localhost:5002/api/cart/test/items \
  -X POST \
  -H "Content-Type: application/json" \
  -d '{"product_id": 1, "quantity": 1}'

# Watch the logs of both services
# See cart making request to search
```

**Discussion:** Network observability, distributed tracing needs

## Common Questions & Answers

**Q: "Is monolith always bad?"**
A: No! Many successful companies run monoliths. Shopify, GitHub, and Basecamp all use monolithic architectures effectively. It's about matching architecture to team and requirements.

**Q: "When should we split a monolith?"**
A: When you have clear bounded contexts, multiple teams that need autonomy, and the operational maturity to handle distributed systems. Not before.

**Q: "Can we have a middle ground?"**
A: Yes! Modular monolith - single deployment but clear module boundaries. Can extract modules to services later if needed.

**Q: "How do we handle authentication in microservices?"**
A: API Gateway pattern with JWT tokens, service mesh for service-to-service auth, or mutual TLS. See AWS API Gateway, Kong, Istio.

**Q: "What about databases?"**
A: Each service should own its data. No shared databases. Use events for cross-service data needs. See event sourcing, CQRS patterns.

**Q: "How do we debug microservices?"**
A: Distributed tracing (Jaeger, Zipkin), centralized logging (ELK, CloudWatch), correlation IDs across requests.

## Production Considerations

Discuss what's missing from this demo for production:

1. **API Gateway** - Single entry point, auth, rate limiting
2. **Service Discovery** - Consul, Eureka (not hardcoded URLs)
3. **Load Balancing** - Distribute traffic across instances
4. **Health Checks** - Kubernetes probes, ELB health checks
5. **Circuit Breakers** - Prevent cascading failures
6. **Monitoring** - Prometheus, Grafana, Datadog
7. **Logging** - Centralized logging, correlation IDs
8. **Tracing** - Jaeger, AWS X-Ray
9. **Secrets Management** - Vault, AWS Secrets Manager
10. **CI/CD** - Separate pipelines per service
11. **Infrastructure as Code** - Terraform, CloudFormation
12. **Container Orchestration** - Kubernetes, ECS

## Demo Tips

1. **Prepare environments beforehand** - Have both running before class
2. **Use separate browser windows** - Show monolith and microservices side-by-side
3. **Keep terminal windows visible** - Show logs in real-time
4. **Have backup** - If live demo fails, have screenshots/video
5. **Draw diagrams** - Whiteboard is your friend for architecture concepts
6. **Code snippets ready** - Have key code sections bookmarked
7. **Know the gotchas** - Port conflicts, CORS issues, etc.

## Extension Topics

### For Advanced Students:

1. **Service Mesh** (Istio, Linkerd)
   - Traffic management
   - Security (mTLS)
   - Observability

2. **Event-Driven Architecture**
   - Replace HTTP with message queues
   - Asynchronous communication
   - Event sourcing

3. **API Gateway Pattern**
   - Kong, AWS API Gateway
   - Rate limiting, authentication
   - Request routing

4. **Database Per Service**
   - Eventual consistency
   - Saga pattern
   - CQRS

5. **Deployment Strategies**
   - Blue-green deployment
   - Canary releases
   - Rolling updates

6. **Chaos Engineering**
   - Intentionally break services
   - Test resilience
   - Chaos Monkey

## AWS Integration Examples

Show how these would run on AWS:

**Monolith:**
- Elastic Beanstalk single environment
- EC2 instance with ASG
- ECS task

**Microservices:**
- ECS/Fargate with Application Load Balancer
- EKS (Kubernetes) with Ingress
- Lambda functions with API Gateway
- App Runner per service

**Demo architecture on AWS:**
```
Route 53
   ↓
CloudFront (frontend)
   ↓
API Gateway
   ↓
├─ Lambda (search) → DynamoDB
└─ Lambda (cart) → ElastiCache
```

## Resources for Students

- Martin Fowler: Microservices Guide
- Sam Newman: Building Microservices
- AWS: Microservices on AWS
- Kubernetes Documentation
- The Phoenix Project (DevOps novel)

## Conclusion

**Key Takeaways:**

1. Both architectures are valid
2. Choose based on team, requirements, and maturity
3. Microservices add complexity - only use when benefits outweigh costs
4. Start simple, evolve as needed
5. Focus on boundaries, not just splitting services

**Call to Action:**
- Try running both versions
- Compare the code
- Think about your projects - which architecture fits?
- Remember: Architecture is about trade-offs, not "best practices"
