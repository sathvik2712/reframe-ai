// Cart management — runs on every page

async function addToCart(productId, productName, quantity = 1) {
  const sessionId = getSessionId();

  try {
    const res = await fetch('/api/cart', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        session_id: sessionId,
        product_id: productId,
        quantity: quantity
      })
    });

    if (res.ok) {
      showToast(`${productName} added to cart!`);
      updateCartCount();
    }
  } catch (err) {
    console.error('Failed to add to cart:', err);
  }
}

async function updateCartCount() {
  try {
    const sessionId = getSessionId();
    const res = await fetch(`/api/cart/${sessionId}`);
    const data = await res.json();
    const badge = document.getElementById('cart-count');
    if (badge) badge.textContent = data.count;
  } catch (err) {
    console.error('Failed to update cart count:', err);
  }
}

function showToast(message) {
  const existing = document.getElementById('novu-toast');
  if (existing) existing.remove();

  const toast = document.createElement('div');
  toast.id = 'novu-toast';
  toast.textContent = message;
  toast.style.cssText = `
    position: fixed;
    bottom: 2rem;
    right: 2rem;
    background: #1a1a1a;
    color: white;
    padding: 1rem 1.5rem;
    border-radius: 8px;
    font-size: 0.9rem;
    z-index: 9999;
    animation: fadeIn 0.3s ease;
  `;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 3000);
}

// Update cart count on every page load
document.addEventListener('DOMContentLoaded', updateCartCount);