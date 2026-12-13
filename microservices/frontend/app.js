// Main application logic for the product listing page

let currentQuery = '';
let currentCategory = '';

// Initialize the page
document.addEventListener('DOMContentLoaded', async () => {
  await loadCategories();
  await loadProducts();
  await updateCartCount();
  setupEventListeners();
});

async function loadCategories() {
  try {
    const categories = await API.getCategories();
    const select = document.getElementById('category-filter');
    categories.forEach(cat => {
      const option = document.createElement('option');
      option.value = cat;
      option.textContent = cat;
      select.appendChild(option);
    });
  } catch (err) {
    console.error('Failed to load categories:', err);
  }
}

async function loadProducts(query = '', category = '') {
  const grid = document.getElementById('products-grid');
  const resultsInfo = document.getElementById('search-results-info');
  const clearBtn = document.getElementById('clear-search');
  
  currentQuery = query;
  currentCategory = category;
  
  try {
    const products = await API.searchProducts(query, category);
    
    if (query || category) {
      let info = `${products.length} result(s)`;
      if (query) info += ` for "${query}"`;
      if (category) info += ` in ${category}`;
      resultsInfo.textContent = info;
      resultsInfo.style.display = 'block';
      clearBtn.style.display = 'inline-block';
    } else {
      resultsInfo.style.display = 'none';
      clearBtn.style.display = 'none';
    }
    
    if (products.length === 0) {
      grid.innerHTML = '<p class="empty-state">No products match your search.</p>';
      return;
    }
    
    grid.innerHTML = products.map(product => `
      <div class="card">
        <span class="category">${escapeHtml(product.category)}</span>
        <h3>${escapeHtml(product.name)}</h3>
        <p>${escapeHtml(product.description)}</p>
        <div class="price">$${product.price.toFixed(2)}</div>
        <div class="muted small">${product.stock} in stock</div>
        <form class="add-form" data-product-id="${product.id}">
          <input type="number" name="quantity" value="1" min="1" max="${product.stock}">
          <button type="submit">Add to cart</button>
        </form>
      </div>
    `).join('');
    
    // Attach event listeners to all add-to-cart forms
    grid.querySelectorAll('.add-form').forEach(form => {
      form.addEventListener('submit', handleAddToCart);
    });
  } catch (err) {
    console.error('Failed to load products:', err);
    grid.innerHTML = '<p class="error">Failed to load products. Please check that the search service is running.</p>';
  }
}

function setupEventListeners() {
  document.getElementById('search-form').addEventListener('submit', (e) => {
    e.preventDefault();
    const query = document.getElementById('search-query').value;
    const category = document.getElementById('category-filter').value;
    loadProducts(query, category);
  });
  
  document.getElementById('clear-search').addEventListener('click', () => {
    document.getElementById('search-query').value = '';
    document.getElementById('category-filter').value = '';
    loadProducts();
  });
}

async function handleAddToCart(e) {
  e.preventDefault();
  const form = e.target;
  const productId = parseInt(form.dataset.productId);
  const quantity = parseInt(form.querySelector('input[name="quantity"]').value);
  
  try {
    await API.addToCart(productId, quantity);
    const product = await API.getProduct(productId);
    showFlash(`Added "${product.name}" to cart!`, 'success');
    await updateCartCount();
  } catch (err) {
    showFlash(err.message, 'error');
  }
}

function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}
