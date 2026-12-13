# Quick Start Guide

This guide will get you running both the monolithic and microservices versions of the shop application.

## Directory Structure

```
.
├── monolith/                      # Monolithic version
│   ├── app.py                     # Single Flask application
│   ├── requirements.txt           # Python dependencies
│   ├── data/
│   │   └── products.json          # Product database
│   ├── static/
│   │   └── style.css              # Styles
│   └── templates/                 # Jinja2 templates
│       ├── base.html
│       ├── index.html
│       ├── cart.html
│       └── 404.html
│
└── microservices/                 # Microservices version
    ├── frontend/                  # Static HTML/JS/CSS
    │   ├── index.html
    │   ├── cart.html
    │   ├── style.css
    │   ├── config.js              # Service URLs
    │   ├── api.js                 # API client
    │   ├── app.js                 # Product listing
    │   └── cart.js                # Cart page
    │
    ├── search-service/            # Search microservice
    │   ├── app.py                 # Flask API
    │   ├── requirements.txt
    │   └── data/
    │       └── products.json
    │
    ├── cart-service/              # Cart microservice
    │   ├── app.py                 # Flask API
    │   └── requirements.txt
    │
    ├── start-all.sh               # Start all services
    ├── stop-all.sh                # Stop all services
    └── README.md                  # Architecture docs
```

## Running the Monolith

### Prerequisites
- Python 3.8 or higher
- pip

### Steps

1. **Navigate to monolith directory:**
   ```bash
   cd monolith
   ```

2. **Create virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**
   ```bash
   python app.py
   ```

5. **Open in browser:**
   ```
   http://localhost:5000
   ```

### That's it! 
Everything runs in a single process. You can browse products, search, and manage your cart.

## Running the Microservices

### Prerequisites
- Python 3.8 or higher
- pip

### Quick Start (Automated)

1. **Make scripts executable (first time only):**
   ```bash
   cd microservices
   chmod +x start-all.sh stop-all.sh
   ```

2. **Start all services:**
   ```bash
   ./start-all.sh
   ```
   
   This will:
   - Create virtual environments for each service
   - Install dependencies
   - Start search service on port 5001
   - Start cart service on port 5002
   - Start frontend on port 8000

3. **Open in browser:**
   ```
   http://localhost:8000
   ```

4. **Stop all services:**
   ```bash
   ./stop-all.sh
   ```

### Manual Start (Step-by-step)

If you prefer to start services manually or the script doesn't work:

**Terminal 1 - Search Service:**
```bash
cd microservices/search-service
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
# Running on http://localhost:5001
```

**Terminal 2 - Cart Service:**
```bash
cd microservices/cart-service
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
# Running on http://localhost:5002
```

**Terminal 3 - Frontend:**
```bash
cd microservices/frontend
python3 -m http.server 8000
# Serving on http://localhost:8000
```

**Open browser:**
```
http://localhost:8000
```

## Testing the APIs

### Monolith API

```bash
# Search products
curl http://localhost:5000/api/products?q=keyboard

# Get single product
curl http://localhost:5000/api/products/1

# Health check
curl http://localhost:5000/health
```

### Microservices APIs

**Search Service:**
```bash
# Search products
curl http://localhost:5001/api/products?q=keyboard

# Get single product
curl http://localhost:5001/api/products/1

# Get categories
curl http://localhost:5001/api/categories

# Health check
curl http://localhost:5001/health
```

**Cart Service:**
```bash
# Get cart
curl http://localhost:5002/api/cart/my-cart-123

# Add to cart
curl -X POST http://localhost:5002/api/cart/my-cart-123/items \
  -H "Content-Type: application/json" \
  -d '{"product_id": 1, "quantity": 2}'

# Update quantity
curl -X PATCH http://localhost:5002/api/cart/my-cart-123/items/1 \
  -H "Content-Type: application/json" \
  -d '{"quantity": 3}'

# Remove item
curl -X DELETE http://localhost:5002/api/cart/my-cart-123/items/1

# Health check
curl http://localhost:5002/health
```

## Troubleshooting

### Port Already in Use

If you get "Address already in use" errors:

**Find and kill processes:**
```bash
# macOS/Linux
lsof -ti:5000 | xargs kill  # Monolith
lsof -ti:5001 | xargs kill  # Search service
lsof -ti:5002 | xargs kill  # Cart service
lsof -ti:8000 | xargs kill  # Frontend
```

### Service Connection Errors

If frontend can't connect to backend services:

1. **Check services are running:**
   ```bash
   curl http://localhost:5001/health
   curl http://localhost:5002/health
   ```

2. **Check config.js:**
   ```javascript
   // microservices/frontend/config.js
   const CONFIG = {
     SEARCH_SERVICE_URL: 'http://localhost:5001',
     CART_SERVICE_URL: 'http://localhost:5002',
   };
   ```

3. **Check browser console** for CORS or network errors

### Dependencies Installation Issues

If pip install fails:

```bash
# Upgrade pip first
pip install --upgrade pip

# Install with verbose output
pip install -r requirements.txt -v
```

## Next Steps

### Compare the Architectures

1. **Look at the code:**
   - `monolith/app.py` - Single file with everything
   - `microservices/*/app.py` - Separate services

2. **Read the documentation:**
   - `ARCHITECTURE.md` - Detailed comparison
   - `microservices/README.md` - Microservices overview

3. **Experiment:**
   - Stop cart service - see what still works in microservices
   - Add a product to both versions
   - Compare startup times
   - Look at network traffic in browser DevTools

### Understanding the Differences

**Key things to notice:**

1. **Monolith:**
   - One `python app.py` command starts everything
   - Function calls: `product = get_product(product_id)`
   - Shared templates and state
   - Single health check

2. **Microservices:**
   - Three separate processes
   - HTTP calls: `requests.get(f"{SEARCH_URL}/api/products/{id}")`
   - Frontend makes API calls to backends
   - Multiple health checks

3. **Network tab in browser:**
   - Monolith: Requests to `localhost:5000` only
   - Microservices: Requests to `5001`, `5002`, and `8000`

## Ports Summary

| Service | Port | URL |
|---------|------|-----|
| Monolith | 5000 | http://localhost:5000 |
| Search Service | 5001 | http://localhost:5001 |
| Cart Service | 5002 | http://localhost:5002 |
| Frontend | 8000 | http://localhost:8000 |

## Common Questions

**Q: Can I change the ports?**
A: Yes! Set environment variables:
```bash
PORT=6001 python search-service/app.py
PORT=6002 python cart-service/app.py
```
Then update `frontend/config.js` with new URLs.

**Q: Why do I need three terminals for microservices?**
A: Each service is an independent process. In production, they'd run on different servers/containers. Use `start-all.sh` to run them all in the background.

**Q: Where is the data stored?**
A: 
- Products: `data/products.json` file
- Cart: In-memory (lost on restart)
- In production, you'd use real databases

**Q: Can I add a new product?**
A: Edit `data/products.json` and restart the service. For production, you'd add API endpoints to manage products.

**Q: Which architecture should I use?**
A: See `ARCHITECTURE.md` section "When to Use Each". For learning and small projects, start with monolith. For large teams and complex domains, consider microservices.

## Resources

- [ARCHITECTURE.md](ARCHITECTURE.md) - Detailed architecture comparison
- [microservices/README.md](microservices/README.md) - Microservices documentation
- [microservices/frontend/README.md](microservices/frontend/README.md) - Frontend docs
- [microservices/search-service/README.md](microservices/search-service/README.md) - Search service docs
- [microservices/cart-service/README.md](microservices/cart-service/README.md) - Cart service docs
