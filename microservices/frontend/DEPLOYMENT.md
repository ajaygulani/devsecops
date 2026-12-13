# Frontend Deployment Guide

This guide explains how the frontend configuration works across different deployment scenarios.

## Architecture Overview

The frontend is a **client-side application** (SPA) that runs in the browser. This means the JavaScript code runs on the user's machine, not on the server. This creates a unique challenge for backend API connectivity:

- **Local Development**: Backend services run on `localhost:5001` and `localhost:5002`
- **Docker Standalone**: Backend services run on different containers with service names
- **Kubernetes**: Backend services run as Kubernetes services with internal DNS names

## Solution: Smart Configuration + Nginx Proxy

We use a two-part solution:

### 1. Smart JavaScript Configuration (config.js)

The `config.js` file detects the environment and uses appropriate URLs:

```javascript
const CONFIG = {
  SEARCH_SERVICE_URL: window.location.hostname === 'localhost' && window.location.port === '8000'
    ? 'http://localhost:5001'  // Local development
    : '/api/search',            // Container/Kubernetes
  CART_SERVICE_URL: window.location.hostname === 'localhost' && window.location.port === '8000'
    ? 'http://localhost:5002'  // Local development
    : '/api/cart',              // Container/Kubernetes
};
```

**How it works:**
- If accessed via `localhost:8000` (Python's http.server), use direct localhost URLs
- Otherwise, use relative URLs that nginx will proxy

### 2. Nginx Reverse Proxy (nginx.conf)

When running in a container, nginx proxies API requests to backend services:

```nginx
location /api/search/ {
    proxy_pass http://search-service:5001/api/;
}

location /api/cart/ {
    proxy_pass http://cart-service:5002/api/;
}
```

**How it works:**
- Browser makes request to `/api/search/products`
- Nginx intercepts and forwards to `http://search-service:5001/api/products`
- Backend service responds through nginx to the browser
- No CORS issues because everything appears to come from the same origin

## Deployment Scenarios

### Scenario 1: Local Development (No Containers)

**Setup:**
```bash
# Terminal 1 - Start search service
cd microservices/search-service
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py

# Terminal 2 - Start cart service
cd microservices/cart-service
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py

# Terminal 3 - Start frontend
cd microservices/frontend
python3 -m http.server 8000
```

**Access:** http://localhost:8000

**How it works:**
- config.js detects `localhost:8000` and uses `http://localhost:5001` and `http://localhost:5002`
- Browser makes direct requests to backend services
- No nginx involved, no CORS issues (Flask-CORS handles it)

### Scenario 2: Docker Standalone

**Setup:**
```bash
# Build images
docker build -t search-service microservices/search-service
docker build -t cart-service microservices/cart-service
docker build -t frontend microservices/frontend

# Create network
docker network create app-network

# Run containers
docker run -d --name search-service --network app-network -p 5001:5001 search-service
docker run -d --name cart-service --network app-network -p 5002:5002 \
  -e SEARCH_SERVICE_URL=http://search-service:5001 cart-service
docker run -d --name frontend --network app-network -p 8080:80 frontend
```

**Access:** http://localhost:8080

**How it works:**
- Browser accesses frontend at `localhost:8080`
- config.js doesn't match `localhost:8000`, so uses `/api/search` and `/api/cart`
- Browser makes request to `http://localhost:8080/api/search/products`
- Nginx in frontend container proxies to `http://search-service:5001/api/products`
- Docker DNS resolves `search-service` to the backend container
- Response flows back through nginx to browser

### Scenario 3: Kubernetes

**Setup:**
```bash
# Start minikube
minikube start

# Deploy services
kubectl apply -f search-service-deployment.yaml
kubectl apply -f cart-service-deployment.yaml
kubectl apply -f frontend-deployment.yaml

# Access via port-forward
kubectl port-forward service/frontend 8080:80
```

**Access:** http://localhost:8080

**How it works:**
- Browser accesses frontend at `localhost:8080`
- config.js doesn't match `localhost:8000`, so uses `/api/search` and `/api/cart`
- Browser makes request to `http://localhost:8080/api/search/products`
- Nginx in frontend pod proxies to `http://search-service:5001/api/products`
- Kubernetes DNS resolves `search-service` to the backend service
- Kubernetes service load balances across search-service pods
- Response flows back through nginx to browser

**Alternative - Kubernetes with Ingress (Production):**
```bash
# Install ingress controller
minikube addons enable ingress

# Create ingress resource
kubectl apply -f ingress.yaml
```

Access: http://myapp.local (configure /etc/hosts)

## Why This Approach?

### ❌ What Doesn't Work

**Hardcoded localhost:**
```javascript
const CONFIG = {
  SEARCH_SERVICE_URL: 'http://localhost:5001',
  CART_SERVICE_URL: 'http://localhost:5002',
};
```
- ✅ Works: Local development
- ❌ Fails: Docker standalone (service names not accessible from browser)
- ❌ Fails: Kubernetes (service names not accessible from browser)

**Hardcoded service names:**
```javascript
const CONFIG = {
  SEARCH_SERVICE_URL: 'http://search-service:5001',
  CART_SERVICE_URL: 'http://cart-service:5002',
};
```
- ❌ Fails: Local development (no such hostname)
- ❌ Fails: Docker standalone (browser can't resolve internal DNS)
- ❌ Fails: Kubernetes (browser can't resolve internal DNS)

**Environment variables in JavaScript:**
```javascript
const CONFIG = {
  SEARCH_SERVICE_URL: process.env.SEARCH_SERVICE_URL,  // ❌ process.env doesn't exist in browser!
};
```
- JavaScript in the browser has no access to container environment variables

### ✅ What Works

**Smart detection + nginx proxy:**
- ✅ Works: Local development (direct localhost URLs)
- ✅ Works: Docker standalone (nginx proxy with docker DNS)
- ✅ Works: Kubernetes (nginx proxy with k8s DNS)
- ✅ Works: Production (nginx proxy with ingress)

## Advanced: Environment-Specific Builds

For production, you might want to build different images for different environments:

### Option A: Build-time configuration

```dockerfile
# Dockerfile.production
FROM nginx:alpine
ARG SEARCH_SERVICE_URL
ARG CART_SERVICE_URL

# Generate config.js at build time
RUN echo "const CONFIG = { \
  SEARCH_SERVICE_URL: '${SEARCH_SERVICE_URL}', \
  CART_SERVICE_URL: '${CART_SERVICE_URL}' \
};" > /usr/share/nginx/html/config.js
```

Build:
```bash
docker build --build-arg SEARCH_SERVICE_URL=https://api.prod.com/search \
             --build-arg CART_SERVICE_URL=https://api.prod.com/cart \
             -f Dockerfile.production -t frontend:prod .
```

### Option B: Runtime configuration with entrypoint script

```dockerfile
FROM nginx:alpine
COPY entrypoint.sh /
ENTRYPOINT ["/entrypoint.sh"]
```

```bash
#!/bin/sh
# entrypoint.sh
cat > /usr/share/nginx/html/config.js << EOF
const CONFIG = {
  SEARCH_SERVICE_URL: '${SEARCH_SERVICE_URL:-/api/search}',
  CART_SERVICE_URL: '${CART_SERVICE_URL:-/api/cart}'
};
EOF
nginx -g 'daemon off;'
```

Run:
```bash
docker run -e SEARCH_SERVICE_URL=https://api.prod.com/search \
           -e CART_SERVICE_URL=https://api.prod.com/cart \
           frontend:prod
```

## Troubleshooting

### "Failed to load products" error

**Check 1: Verify backend services are running**
```bash
# Docker
docker ps | grep -E "search-service|cart-service"

# Kubernetes
kubectl get pods
```

**Check 2: Test backend services directly**
```bash
# Docker
curl http://localhost:5001/health
curl http://localhost:5002/health

# Kubernetes
kubectl port-forward service/search-service 5001:5001
curl http://localhost:5001/health
```

**Check 3: Verify nginx configuration**
```bash
# Docker
docker exec frontend cat /etc/nginx/conf.d/default.conf

# Kubernetes
kubectl exec -it <frontend-pod> -- cat /etc/nginx/conf.d/default.conf
```

**Check 4: Check nginx logs**
```bash
# Docker
docker logs frontend

# Kubernetes
kubectl logs <frontend-pod>
```

**Check 5: Browser console**
Open browser developer tools (F12) → Console tab
Look for CORS errors, 404s, or network errors

### CORS errors

If you see CORS errors, it means the browser is making cross-origin requests. This should NOT happen with the nginx proxy approach. If it does:

1. Verify nginx.conf is correctly copied to the container
2. Verify config.js is using relative URLs (`/api/search`, not `http://localhost:5001`)
3. Clear browser cache and reload

### Connection refused

If nginx can't connect to backend services:

**Docker:** Verify all containers are on the same network
```bash
docker network inspect app-network
```

**Kubernetes:** Verify services are running and have endpoints
```bash
kubectl get services
kubectl get endpoints
```

## Summary

| Scenario | Frontend URL | Backend URL in JS | Nginx Proxy | Backend Resolution |
|----------|-------------|-------------------|-------------|-------------------|
| Local Dev | localhost:8000 | http://localhost:5001 | No | Direct connection |
| Docker | localhost:8080 | /api/search | Yes | Docker DNS |
| Kubernetes | localhost:8080 | /api/search | Yes | K8s DNS |
| Production | myapp.com | /api/search | Yes | K8s DNS + Ingress |

The key insight: **The browser always talks to the frontend origin, and nginx proxies to backends when needed.**
