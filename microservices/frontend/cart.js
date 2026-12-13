// Cart page logic

document.addEventListener('DOMContentLoaded', async () => {
  await loadCart();
  await updateCartCount();
});

async function loadCart() {
  const container = document.getElementById('cart-container');
  
  try {
    const cart = await API.getCart();
    
    if (cart.items.length === 0) {
      container.innerHTML = '<p class="empty-state">Your cart is empty. <a href="index.html">Keep shopping</a>.</p>';
      return;
    }
    
    container.innerHTML = `
      <table class="cart">
        <thead>
          <tr>
            <th>Product</th>
            <th>Price</th>
            <th>Quantity</th>
            <th>Subtotal</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          ${cart.items.map(item => `
            <tr>
              <td>${escapeHtml(item.name)}</td>
              <td>$${item.unit_price.toFixed(2)}</td>
              <td>
                <div class="inline">
                  <input type="number" 
                         value="${item.quantity}" 
                         min="0" 
                         max="${item.stock}"
                         data-product-id="${item.product_id}">
                  <button onclick="updateQuantity(${item.product_id})">Update</button>
                </div>
              </td>
              <td>$${item.line_total.toFixed(2)}</td>
              <td>
                <button class="danger" onclick="removeItem(${item.product_id})">Remove</button>
              </td>
            </tr>
          `).join('')}
        </tbody>
        <tfoot>
          <tr>
            <td colspan="3"><strong>Total (${cart.item_count} items)</strong></td>
            <td colspan="2"><strong>$${cart.total.toFixed(2)}</strong></td>
          </tr>
        </tfoot>
      </table>
    `;
  } catch (err) {
    console.error('Failed to load cart:', err);
    container.innerHTML = '<p class="error">Failed to load cart. Please check that the cart service is running.</p>';
  }
}

async function updateQuantity(productId) {
  const input = document.querySelector(`input[data-product-id="${productId}"]`);
  const quantity = parseInt(input.value);
  
  try {
    await API.updateCartItem(productId, quantity);
    showFlash('Cart updated!', 'success');
    await loadCart();
    await updateCartCount();
  } catch (err) {
    showFlash(err.message, 'error');
  }
}

async function removeItem(productId) {
  try {
    await API.removeFromCart(productId);
    showFlash('Item removed!', 'success');
    await loadCart();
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
