// API client for microservices communication
// This demonstrates the network calls that replace in-process function calls

const API = {
  // Search Service API
  async searchProducts(query = '', category = '') {
    const params = new URLSearchParams();
    if (query) params.append('q', query);
    if (category) params.append('category', category);
    
    const url = `${CONFIG.SEARCH_SERVICE_URL}/api/products?${params}`;
    const response = await fetch(url);
    if (!response.ok) throw new Error(`Search failed: ${response.statusText}`);
    return response.json();
  },

  async getProduct(productId) {
    const url = `${CONFIG.SEARCH_SERVICE_URL}/api/products/${productId}`;
    const response = await fetch(url);
    if (!response.ok) throw new Error(`Product not found: ${response.statusText}`);
    return response.json();
  },

  async getCategories() {
    const url = `${CONFIG.SEARCH_SERVICE_URL}/api/categories`;
    const response = await fetch(url);
    if (!response.ok) throw new Error(`Failed to fetch categories: ${response.statusText}`);
    return response.json();
  },

  // Cart Service API
  async getCart() {
    const cartId = getCartId();
    const url = `${CONFIG.CART_SERVICE_URL}/api/cart/${cartId}`;
    const response = await fetch(url);
    if (!response.ok) throw new Error(`Cart fetch failed: ${response.statusText}`);
    return response.json();
  },

  async addToCart(productId, quantity = 1) {
    const cartId = getCartId();
    const url = `${CONFIG.CART_SERVICE_URL}/api/cart/${cartId}/items`;
    const response = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ product_id: productId, quantity })
    });
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.error || 'Failed to add to cart');
    }
    return response.json();
  },

  async updateCartItem(productId, quantity) {
    const cartId = getCartId();
    const url = `${CONFIG.CART_SERVICE_URL}/api/cart/${cartId}/items/${productId}`;
    const response = await fetch(url, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ quantity })
    });
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.error || 'Failed to update cart');
    }
    return response.json();
  },

  async removeFromCart(productId) {
    const cartId = getCartId();
    const url = `${CONFIG.CART_SERVICE_URL}/api/cart/${cartId}/items/${productId}`;
    const response = await fetch(url, { method: 'DELETE' });
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.error || 'Failed to remove item');
    }
    return response.json();
  }
};

// Cart ID management (stored in localStorage, like a client-side session)
function getCartId() {
  let cartId = localStorage.getItem('cart_id');
  if (!cartId) {
    cartId = generateId();
    localStorage.setItem('cart_id', cartId);
  }
  return cartId;
}

function generateId() {
  return 'cart_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
}

// UI helper functions
function showFlash(message, type = 'success') {
  const container = document.getElementById('flash-messages');
  const flash = document.createElement('div');
  flash.className = `flash ${type}`;
  flash.textContent = message;
  container.appendChild(flash);
  setTimeout(() => flash.remove(), 5000);
}

async function updateCartCount() {
  try {
    const cart = await API.getCart();
    const counts = document.querySelectorAll('#cart-count');
    counts.forEach(el => el.textContent = cart.item_count);
  } catch (err) {
    console.error('Failed to update cart count:', err);
  }
}
