# Demo 2: Containerizing Microservices with Docker

This demo walks through building Docker images for each microservice, running them as containers, verifying the application works, and cleaning up.

## Prerequisites

- Docker Desktop installed and running
- Completed Demo 1 (or have the microservices code ready)
- Terminal/Command line access

## Overview

We'll containerize three microservices:
1. **Search Service** - Product catalog and search (Port 5001)
2. **Cart Service** - Shopping cart operations (Port 5002)
3. **Frontend** - Static web application (Port 8080)

---

## Step 1: Build Docker Images

### Build Search Service Image

```bash
cd microservices/search-service
docker build -t search-service:latest .
cd ../..
```

**Expected Output:**
```
[+] Building 15.3s (12/12) FINISHED
=> [internal] load build definition from Dockerfile
=> => transferring dockerfile: 893B
=> [internal] load .dockerignore
=> ...
=> => naming to docker.io/library/search-service:latest
```

### Build Cart Service Image

```bash
cd microservices/cart-service
docker build -t cart-service:1.0 .
cd ../..
```

**Expected Output:**
```
[+] Building 16.1s (11/11) FINISHED
=> [internal] load build definition from Dockerfile
=> ...
=> => naming to docker.io/library/cart-service:1.0
```

### Build Frontend Image

```bash
cd microservices/frontend
docker build -t frontend:1.0 .
cd ../..
```

**Expected Output:**
```
[+] Building 8.2s (10/10) FINISHED
=> [internal] load build definition from Dockerfile
=> ...
=> => naming to docker.io/library/frontend:latest
```

### Verify Images Were Created

```bash
docker images | grep -E "search-service|cart-service|frontend"
```

**Expected Output:**
```
frontend         latest    abc123def456   2 minutes ago   45MB
cart-service     latest    def456ghi789   3 minutes ago   180MB
search-service   latest    ghi789jkl012   4 minutes ago   175MB
```

---

## Step 2: Create and Run Containers

### Create a Docker Network

First, create a network so containers can communicate with each other:

```bash
docker network create microservices-network
```

### Run Search Service Container

```bash
docker run -d \
  --name search-service \
  --network microservices-network \
  -p 5001:5001 \
  search-service:1.0
```

**Verify it's running:**
```bash
docker ps | grep search-service
curl http://localhost:5001/health
```

**Expected Response:**
```json
{"service":"search-service","status":"ok"}
```

### Run Cart Service Container

```bash
docker run -d \
  --name cart-service \
  --network microservices-network \
  -p 5002:5002 \
  -e SEARCH_SERVICE_URL=http://search-service:5001 \
  cart-service:1.0
```

**Verify it's running:**
```bash
docker ps | grep cart-service
curl http://localhost:5002/health
```

**Expected Response:**
```json
{"service":"cart-service","status":"ok"}
```

### Run Frontend Container

```bash
docker run -d \
  --name frontend \
  --network microservices-network \
  -p 8080:80 \
  frontend:latest
```

**Verify it's running:**
```bash
docker ps | grep frontend
curl http://localhost:8080
```

### View All Running Containers

```bash
docker ps
```

**Expected Output:**
```
CONTAINER ID   IMAGE                  COMMAND                  CREATED          STATUS          PORTS                    NAMES
abc123def456   frontend:latest        "nginx -g 'daemon of…"   10 seconds ago   Up 9 seconds    0.0.0.0:8080->80/tcp     frontend
def456ghi789   cart-service:latest    "python app.py"          30 seconds ago   Up 29 seconds   0.0.0.0:5002->5002/tcp   cart-service
ghi789jkl012   search-service:latest  "python app.py"          50 seconds ago   Up 49 seconds   0.0.0.0:5001->5001/tcp   search-service
```

---

## Step 3: Test the Application

### Test Search Service

```bash
# Get all products
curl http://localhost:5001/api/products

# Search for a product
curl "http://localhost:5001/api/products?q=laptop"

# Get a specific product
curl http://localhost:5001/api/products/1

# Get categories
curl http://localhost:5001/api/categories
```

### Test Cart Service

```bash
# Add item to cart
curl -X POST http://localhost:5002/api/cart/test-cart-123/items \
  -H "Content-Type: application/json" \
  -d '{"product_id": 1, "quantity": 2}'

# Get cart contents
curl http://localhost:5002/api/cart/test-cart-123

# Update cart item
curl -X PATCH http://localhost:5002/api/cart/test-cart-123/items/1 \
  -H "Content-Type: application/json" \
  -d '{"quantity": 3}'

# Remove item from cart
curl -X DELETE http://localhost:5002/api/cart/test-cart-123/items/1
```

### Test Frontend in Browser

1. Open your browser and navigate to: **http://localhost:8080**
2. You should see the product listing page
3. Try searching for products
4. Add items to your cart
5. Click on the cart icon to view your cart
6. Update quantities or remove items

**Note:** The frontend needs to be configured to connect to the containerized services. Update `microservices/frontend/config.js` before building the image:

```javascript
const CONFIG = {
  SEARCH_SERVICE_URL: 'http://localhost:5001',
  CART_SERVICE_URL: 'http://localhost:5002',
};
```

### View Container Logs

```bash
# View search service logs
docker logs search-service

# View cart service logs
docker logs cart-service

# View frontend logs
docker logs frontend

# Follow logs in real-time (Ctrl+C to exit)
docker logs -f search-service
```

### Check Container Health

```bash
# Check health status
docker inspect --format='{{.State.Health.Status}}' search-service
docker inspect --format='{{.State.Health.Status}}' cart-service
docker inspect --format='{{.State.Health.Status}}' frontend
```

---

## Step 4: Stop Containers

Stop all running containers:

```bash
docker stop search-service
docker stop cart-service
docker stop frontend
```

**Verify containers are stopped:**
```bash
docker ps -a | grep -E "search-service|cart-service|frontend"
```

**Expected Output:**
```
abc123def456   frontend:latest        ...   Exited (0) 5 seconds ago              frontend
def456ghi789   cart-service:latest    ...   Exited (0) 10 seconds ago             cart-service
ghi789jkl012   search-service:latest  ...   Exited (0) 15 seconds ago             search-service
```

---

## Step 5: Delete Containers

Remove all stopped containers:

```bash
docker rm search-service
docker rm cart-service
docker rm frontend
```

**Verify containers are deleted:**
```bash
docker ps -a | grep -E "search-service|cart-service|frontend"
```

**Expected Output:** (no output - containers are gone)

### Delete the Docker Network

```bash
docker network rm microservices-network
```

---

## Step 6: Clean Up Images (Optional)

If you want to delete the images as well:

```bash
docker rmi search-service:latest
docker rmi cart-service:latest
docker rmi frontend:latest
```

**Verify images are deleted:**
```bash
docker images | grep -E "search-service|cart-service|frontend"
```

---

## Troubleshooting

### Container Won't Start

```bash
# Check container logs
docker logs <container-name>

# Inspect container details
docker inspect <container-name>
```

### Port Already in Use

```bash
# Find what's using the port (macOS/Linux)
lsof -i :5001
lsof -i :5002
lsof -i :8080

# Kill the process or use different ports
docker run -p 5003:5001 search-service:latest
```

### Container Can't Connect to Another Container

```bash
# Verify all containers are on the same network
docker network inspect microservices-network

# Check if service names resolve
docker exec cart-service ping search-service
```

### Image Build Fails

```bash
# Clean Docker build cache
docker builder prune

# Rebuild without cache
docker build --no-cache -t search-service:latest .
```

---

## Quick Reference Commands

```bash
# Build all images
docker build -t search-service:latest microservices/search-service
docker build -t cart-service:latest microservices/cart-service
docker build -t frontend:latest microservices/frontend

# Run all containers
docker network create microservices-network
docker run -d --name search-service --network microservices-network -p 5001:5001 search-service:latest
docker run -d --name cart-service --network microservices-network -p 5002:5002 -e SEARCH_SERVICE_URL=http://search-service:5001 cart-service:latest
docker run -d --name frontend --network microservices-network -p 8080:80 frontend:latest

# Stop all containers
docker stop search-service cart-service frontend

# Remove all containers
docker rm search-service cart-service frontend

# Remove network
docker network rm microservices-network

# Clean up everything (images too)
docker rmi search-service:latest cart-service:latest frontend:latest
```

---

## Key Takeaways

1. **Docker Images** - Self-contained packages with application code and dependencies
2. **Docker Containers** - Running instances of Docker images
3. **Docker Networks** - Allow containers to communicate with each other
4. **Port Mapping** - Expose container ports to the host machine (`-p host:container`)
5. **Environment Variables** - Configure containers at runtime (`-e KEY=VALUE`)
6. **Health Checks** - Monitor container health automatically
7. **Container Lifecycle** - Build → Run → Stop → Remove

---

## Next Steps

- **Demo 3:** Deploy to AWS using ECS or EKS
- **Demo 4:** Add monitoring and logging with CloudWatch
- **Demo 5:** Implement CI/CD pipeline with AWS CodePipeline
- **Demo 6:** Add container orchestration with Docker Compose
