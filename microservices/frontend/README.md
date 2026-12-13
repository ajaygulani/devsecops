# Frontend - Static Web Application

Pure client-side application built with HTML, CSS, and vanilla JavaScript.

## Overview

The frontend is a **single-page application (SPA)** that runs entirely in the browser. It makes API calls to backend microservices to fetch data and perform operations.

## Key Files

- `index.html` - Product listing page
- `cart.html` - Shopping cart page
- `style.css` - All styles
- `config.js` - Service endpoint configuration
- `api.js` - API client for communicating with microservices
- `app.js` - Product listing logic
- `cart.js` - Shopping cart logic

## Architecture

```
┌─────────────────────────────────────┐
│          Browser (Frontend)         │
│                                     │
│  ┌────────────────────────────┐   │
│  │  HTML/CSS (UI)             │   │
│  └────────────┬───────────────┘   │
│               │                     │
│  ┌────────────▼───────────────┐   │
│  │  JavaScript (api.js)       │   │
│  │  - API client              │   │
│  │  - Makes HTTP calls        │   │
│  └────┬──────────────────┬────┘   │
└───────┼──────────────────┼─────────┘
        │                  │
        │ HTTP             │ HTTP
        ▼                  ▼
   Search Service     Cart Service
   (localhost:5001)   (localhost:5002)
```

## Running

```bash
cd frontend
python3 -m http.server 8000
```

Then open http://localhost:8000 in your browser.

## Configuration

Edit `config.js` to point to your microservices:

```javascript
const CONFIG = {
  SEARCH_SERVICE_URL: 'http://localhost:5001',
  CART_SERVICE_URL: 'http://localhost:5002',
};
```

## Features

### Product Listing (`index.html`)
- Display all products
- Search by keyword
- Filter by category
- Add items to cart

### Shopping Cart (`cart.html`)
- View cart items
- Update quantities
- Remove items
- See total price

## Cart ID Management

The frontend generates a unique `cart_id` and stores it in `localStorage`. This ID is sent with every cart API request to identify which cart belongs to which user.

```javascript
// From api.js
function getCartId() {
  let cartId = localStorage.getItem('cart_id');
  if (!cartId) {
    cartId = generateId();
    localStorage.setItem('cart_id', cartId);
  }
  return cartId;
}
```

## API Communication

All API calls go through the `API` object in `api.js`:

```javascript
// Search products
const products = await API.searchProducts('keyboard', 'Electronics');

// Add to cart
await API.addToCart(productId, quantity);

// Get cart
const cart = await API.getCart();
```

## Error Handling

The frontend displays error messages from backend services:

```javascript
try {
  await API.addToCart(productId, quantity);
  showFlash('Added to cart!', 'success');
} catch (err) {
  showFlash(err.message, 'error');
}
```

## Production Considerations

For production deployment:

1. **Build Process** - Use webpack/vite for bundling and optimization
2. **Environment Config** - Use environment variables for service URLs
3. **CDN** - Serve static assets from a CDN
4. **API Gateway** - Route all API calls through a single gateway
5. **Authentication** - Add JWT tokens to API requests
6. **HTTPS** - Always use HTTPS in production
7. **Caching** - Add service worker for offline capability
8. **Error Boundaries** - Better error handling and reporting
9. **Analytics** - Track user interactions
10. **A/B Testing** - Feature flags and experiments
