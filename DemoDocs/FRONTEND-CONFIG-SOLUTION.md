# Frontend Configuration Solution

## The Problem

The frontend is a client-side JavaScript application that needs to connect to backend services. The challenge is that it needs to work in three different environments:

1. **Local Development** - Backend services at `localhost:5001` and `localhost:5002`
2. **Docker Standalone** - Backend services as containers with Docker DNS names
3. **Kubernetes** - Backend services as K8s services with internal DNS names

Hardcoding URLs doesn't work because:
- Hardcoded `localhost` fails in Docker/Kubernetes
- Hardcoded service names fail in local development
- Browser JavaScript can't access container environment variables

## The Solution

We use a **two-part solution**:

### Part 1: Smart JavaScript Configuration

The `microservices/frontend/config.js` file detects the environment:

```javascript
const CONFIG = {
  SEARCH_SERVICE_URL: window.location.hostname === 'localhost' && window.location.port === '8000'
    ? 'http://localhost:5001'  // Local development with Python http.server
    : '/api/search',            // Container/Kubernetes with nginx proxy
  CART_SERVICE_URL: window.location.hostname === 'localhost' && window.location.port === '8000'
    ? 'http://localhost:5002'  // Local development with Python http.server
    : '/api/cart',              // Container/Kubernetes with nginx proxy
};
```

**Logic:**
- If accessed via `localhost:8000` → Use direct URLs to backend services
- Otherwise → Use relative URLs that nginx will proxy

### Part 2: Nginx Reverse Proxy

The `microservices/frontend/nginx.conf` file configures nginx to proxy API requests:

```nginx
# Proxy search service API
location /api/search/ {
    proxy_pass http://search-service:5001/api/;
    proxy_http_version 1.1;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
}

# Proxy cart service API
location /api/cart/ {
    proxy_pass http://cart-service:5002/api/;
    proxy_http_version 1.1;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
}
```

**How it works:**
1. Browser makes request to `/api/search/products`
2. Nginx intercepts and forwards to `http://search-service:5001/api/products`
3. Docker/Kubernetes DNS resolves `search-service` to the actual backend
4. Response flows back through nginx to the browser
5. No CORS issues because everything appears to come from the same origin

## How It Works in Each Environment

### Local Development (No Containers)

```bash
# Terminal 1
cd microservices/search-service
python app.py  # Runs on localhost:5001

# Terminal 2
cd microservices/cart-service
python app.py  # Runs on localhost:5002

# Terminal 3
cd microservices/frontend
python3 -m http.server 8000  # Serves on localhost:8000
```

**Flow:**
```
Browser (localhost:8000)
  ↓ config.js detects localhost:8000
  ↓ Uses http://localhost:5001
  ↓
Direct HTTP request
  ↓
Backend Service (localhost:5001)
```

### Docker Standalone

```bash
docker network create app-network
docker run -d --name search-service --network app-network -p 5001:5001 search-service
docker run -d --name cart-service --network app-network -p 5002:5002 cart-service
docker run -d --name frontend --network app-network -p 8080:80 frontend
```

**Flow:**
```
Browser (localhost:8080)
  ↓ config.js doesn't match localhost:8000
  ↓ Uses /api/search
  ↓
Nginx in Frontend Container
  ↓ Proxies to http://search-service:5001
  ↓ Docker DNS resolves search-service
  ↓
Backend Container (search-service)
```

### Kubernetes

```bash
kubectl apply -f search-service-deployment.yaml
kubectl apply -f cart-service-deployment.yaml
kubectl apply -f frontend-deployment.yaml
kubectl port-forward service/frontend 8080:80
```

**Flow:**
```
Browser (localhost:8080)
  ↓ config.js doesn't match localhost:8000
  ↓ Uses /api/search
  ↓
Port Forward to Frontend Pod
  ↓
Nginx in Frontend Pod
  ↓ Proxies to http://search-service:5001
  ↓ Kubernetes DNS resolves search-service
  ↓ Kubernetes Service load balances
  ↓
Backend Pod (search-service-xxx-yyy)
```

## Key Benefits

✅ **Single Configuration**: No need to rebuild images for different environments
✅ **No CORS Issues**: All requests appear to come from the same origin
✅ **Environment Agnostic**: Works in local dev, Docker, and Kubernetes
✅ **No Manual Port-Forwarding**: Only frontend needs to be exposed
✅ **Production Ready**: Nginx proxy is a standard production pattern

## Files Modified

1. **microservices/frontend/config.js** - Smart environment detection
2. **microservices/frontend/nginx.conf** - Nginx proxy configuration (NEW)
3. **microservices/frontend/Dockerfile** - Updated to use nginx.conf
4. **DemoDocs/Demo4.md** - Updated to remove backend port-forwarding requirement

## Migration Steps

If you already have images built, rebuild the frontend:

```bash
cd microservices/frontend

# Rebuild the image
docker build -t frontend:latest .

# Tag for Docker Hub
docker tag frontend:latest ajaygulani/frontend:v1.1

# Push to Docker Hub
docker push ajaygulani/frontend:v1.1

# Update Kubernetes deployment to use new version
kubectl set image deployment/frontend frontend=ajaygulani/frontend:v1.1
```

Or update the deployment YAML to use `v1.1` and reapply:

```yaml
spec:
  containers:
  - name: frontend
    image: ajaygulani/frontend:v1.1
```

```bash
kubectl apply -f frontend-deployment.yaml
```

## Testing

### Test Local Development

```bash
cd microservices/frontend
python3 -m http.server 8000

# In browser console (F12 → Console):
console.log(CONFIG)
# Should show: { SEARCH_SERVICE_URL: "http://localhost:5001", ... }
```

### Test Docker

```bash
docker run -d --name frontend -p 8080:80 frontend:latest

# Check nginx config
docker exec frontend cat /etc/nginx/conf.d/default.conf

# Should show proxy_pass directives
```

### Test Kubernetes

```bash
kubectl port-forward service/frontend 8080:80

# In browser console (F12 → Console):
console.log(CONFIG)
# Should show: { SEARCH_SERVICE_URL: "/api/search", ... }

# Check nginx config in pod
kubectl exec -it <frontend-pod> -- cat /etc/nginx/conf.d/default.conf
```

## Troubleshooting

### Still seeing "Failed to load products"

1. **Check nginx config is in the image:**
   ```bash
   docker run --rm frontend:latest cat /etc/nginx/conf.d/default.conf
   ```

2. **Verify backend services are running:**
   ```bash
   kubectl get pods
   kubectl get services
   ```

3. **Test backend from inside cluster:**
   ```bash
   kubectl run curl-test --image=curlimages/curl:latest --rm -it --restart=Never -- \
     curl -s http://search-service:5001/health
   ```

4. **Check frontend logs:**
   ```bash
   kubectl logs -l app=frontend
   ```

5. **Check browser console for errors** (F12 → Console tab)

### Still seeing CORS errors

CORS errors mean the browser is making cross-origin requests. This should NOT happen with the nginx proxy.

If you see CORS errors:
1. Verify you rebuilt the frontend image with the new nginx.conf
2. Verify config.js is using relative URLs in the browser console
3. Clear browser cache and reload (Cmd+Shift+R or Ctrl+Shift+R)

## Summary

| Environment | Access URL | JavaScript URLs | Nginx Proxy | Backend Resolution |
|-------------|-----------|-----------------|-------------|-------------------|
| Local Dev | localhost:8000 | http://localhost:5001 | No | Direct connection |
| Docker | localhost:8080 | /api/search | Yes | Docker DNS |
| Kubernetes | localhost:8080 | /api/search | Yes | Kubernetes DNS |

The solution is elegant because:
- No environment variables needed in JavaScript
- No rebuilding images for different environments
- No complex service mesh or ingress required
- Works the same way in Docker and Kubernetes
- Production-ready architecture
