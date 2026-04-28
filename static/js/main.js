/**
 * Bhagya Lakshmi Rice Stores — Shared JS
 */

document.addEventListener('DOMContentLoaded', () => {
    // Mobile Menu Toggle (Simplified for now)
    const logo = document.querySelector('.logo');
    logo.addEventListener('click', (e) => {
        if (window.innerWidth < 768 && e.target === logo) {
            // Logic for mobile drawer can go here
        }
    });

    // Initialize Cart Count on Load
    updateCartBadge();
});

/**
 * Update the cart badge number from the API
 */
async function updateCartBadge() {
    try {
        const response = await fetch('/api/cart');
        const data = await response.json();
        const badge = document.getElementById('cart-count-badge');
        if (badge) {
            badge.textContent = data.count || 0;
            if (data.count > 0) {
                badge.style.display = 'block';
            }
        }
    } catch (error) {
        console.error('Error updating cart badge:', error);
    }
}

/**
 * Toast Notification System
 */
function showToast(message, type = 'success') {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.style.cssText = `
        background: ${type === 'success' ? '#2D6A4F' : '#FF4757'};
        color: white;
        padding: 15px 25px;
        border-radius: 10px;
        margin-bottom: 10px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.15);
        display: flex;
        align-items: center;
        gap: 12px;
        animation: slideIn 0.3s ease forwards;
        font-weight: 600;
    `;

    const icon = type === 'success' ? 'fa-check-circle' : 'fa-exclamation-circle';
    toast.innerHTML = `<i class="fas ${icon}"></i> ${message}`;

    container.appendChild(toast);

    // Auto-remove
    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease forwards';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

// Add animation styles dynamically
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
`;
document.head.appendChild(style);

/**
 * Global Add to Cart Function
 */
async function addToCart(productId, quantity = 1) {
    try {
        const response = await fetch('/api/cart', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ product_id: productId, quantity })
        });
        const data = await response.json();
        
        if (response.ok) {
            showToast('Added to cart successfully!');
            updateCartBadge();
        } else {
            showToast(data.error || 'Failed to add item', 'error');
        }
    } catch (error) {
        showToast('Network error', 'error');
    }
}

/**
 * Global Add Subscription Function
 */
async function addSubscriptionToCart(planId) {
    try {
        const response = await fetch('/api/cart', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ subscription_id: planId, is_subscription: true })
        });
        const data = await response.json();
        
        if (response.ok) {
            showToast('Plan added to cart!');
            updateCartBadge();
            // Redirect to cart for subscriptions as they are usually high intent
            setTimeout(() => window.location.href = '/cart', 1000);
        } else {
            showToast(data.message || 'Failed to add plan', 'error');
        }
    } catch (error) {
        showToast('Network error', 'error');
    }
}
