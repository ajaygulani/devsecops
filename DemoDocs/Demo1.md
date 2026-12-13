# Demo 1: Starting Microservices Step-by-Step

## Prerequisites
- Python 3.8 or higher installed
- Terminal/Command Prompt access

## Step 1: Start the Search Microservice

### Terminal 1 - Search Service

```bash
# Navigate to search service directory
cd microservices/search-service

# Create and activate virtual environment (first time only)
python3 -m venv venv
source venv/bin/activate

# Install dependencies (first time only)
pip install -r requirements.txt

# Start the search service
python app.py
```

**Expected Output:**
```
 * Running on http://0.0.0.0:5001
```

### Test the Search Service

Open a new terminal and run:

```bash
# Test health check
curl http://localhost:5001/health

# Expected: {"service":"search-service","status":"ok"}
```

```bash
# Test get all products
curl http://localhost:5001/api/products

# Expected: JSON array of all products
```

```bash
# Test search with query
curl "http://localhost:5001/api/products?q=keyboard"

# Expected: JSON array of products matching "keyboard"
```

```bash
# Test get single product
curl http://localhost:5001/api/products/1

# Expected: JSON object for product ID 1
```

```bash
# Test get categories
curl http://localhost:5001/api/categories

# Expected: ["Apparel","Books","Electronics","Home Office"]
```

---

## Step 2: Start the Cart Microservice

### Terminal 2 - Cart Service

```bash
# Navigate to cart service directory
cd microservices/cart-service

# Create and activate virtual environment (first time only)
python3 -m venv venv
source venv/bin/activate

# Install dependencies (first time only)
pip install -r requirements.txt

# Start the cart service
python app.py
```

**Expected Output:**
```
 * Running on http://0.0.0.0:5002
```

### Test the Cart Service

Open a new terminal and run:

```bash
# Test health check
curl http://localhost:5002/health

# Expected: {"service":"cart-service","status":"ok"}
```

```bash
# Test get empty cart
curl http://localhost:5002/api/cart/test-cart-123

# Expected: {"item_count":0,"items":[],"total":0.0}
```

```bash
# Test add item to cart
curl -X POST http://localhost:5002/api/cart/test-cart-123/items \
  -H "Content-Type: application/json" \
  -d '{"product_id": 1, "quantity": 2}'

# Expected: Cart summary with added item
```

```bash
# Test get cart with items
curl http://localhost:5002/api/cart/test-cart-123

# Expected: Cart summary showing 2 items
```

```bash
# Test update item quantity
curl -X PATCH http://localhost:5002/api/cart/test-cart-123/items/1 \
  -H "Content-Type: application/json" \
  -d '{"quantity": 5}'

# Expected: Cart summary with updated quantity
```

```bash
# Test remove item from cart
curl -X DELETE http://localhost:5002/api/cart/test-cart-123/items/1

# Expected: Cart summary with item removed
```

---

## Step 3: Start the Frontend Website

### Terminal 3 - Frontend

```bash
# Navigate to frontend directory
cd microservices/frontend

# Start simple HTTP server
python3 -m http.server 8000
```

**Expected Output:**
```
Serving HTTP on 0.0.0.0 port 8000 (http://0.0.0.0:8000/) ...
```

---

## Step 4: Access the Website

1. Open your web browser
2. Navigate to: **http://localhost:8000**
3. You should see the ShopMicro homepage with products

### Test the Website Functionality

1. **Browse Products**
   - Products should load on the page
   - You should see 12 products displayed

2. **Search Products**
   - Type "keyboard" in the search box
   - Click "Search"
   - Should show filtered results

3. **Filter by Category**
   - Select "Electronics" from the category dropdown
   - Click "Search"
   - Should show only electronics products

4. **Add to Cart**
   - Click "Add to cart" on any product
   - Cart count should increase in the header
   - Should see success message

5. **View Cart**
   - Click "Cart" in the header
   - Should see items you added
   - Verify prices and quantities

6. **Update Quantity**
   - Change quantity in cart
   - Click "Update"
   - Should see updated total

7. **Remove Item**
   - Click "Remove" on an item
   - Item should disappear from cart
   - Cart count should decrease

---

## Verification Checklist

- [ ] Search service running on port 5001
- [ ] Cart service running on port 5002
- [ ] Frontend running on port 8000
- [ ] Can browse products
- [ ] Can search products
- [ ] Can add items to cart
- [ ] Can view cart
- [ ] Can update cart quantities
- [ ] Can remove items from cart

---

## Stopping the Services

Press `Ctrl+C` in each terminal to stop the services.

Or run from the microservices directory:
```bash
cd microservices
./stop-all.sh
```

---

## Troubleshooting

### Port Already in Use
```bash
# Kill process on port 5001
lsof -ti:5001 | xargs kill

# Kill process on port 5002
lsof -ti:5002 | xargs kill

# Kill process on port 8000
lsof -ti:8000 | xargs kill
```

### Services Not Communicating
- Verify all three services are running
- Check browser console for errors (F12)
- Verify service URLs in `frontend/config.js`

### Dependencies Not Installing
```bash
# Upgrade pip
pip install --upgrade pip

# Retry installation
pip install -r requirements.txt
```
