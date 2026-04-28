/**
 * Cart & Checkout Logic
 */

document.addEventListener('DOMContentLoaded', () => {
    loadCart();

    const checkoutForm = document.getElementById('checkout-form');
    if (checkoutForm) {
        checkoutForm.addEventListener('submit', handleCheckout);
    }
});

async function loadCart() {
    try {
        const response = await fetch('/api/cart');
        const data = await response.json();

        const emptyCart = document.getElementById('empty-cart');
        const cartContent = document.getElementById('cart-content');
        const itemsList = document.getElementById('cart-items-list');

        if (data.items.length === 0) {
            emptyCart.style.display = 'block';
            cartContent.style.display = 'none';
        } else {
            emptyCart.style.display = 'none';
            cartContent.style.display = 'grid';
            
            renderCartItems(data.items);
            updateSummary(data.total);
        }
    } catch (error) {
        console.error('Error loading cart:', error);
    }
}

function renderCartItems(items) {
    const list = document.getElementById('cart-items-list');
    list.innerHTML = items.map(item => `
        <div class="cart-item">
            <div style="background: #f8f9fa; border-radius: 10px; width: 80px; height: 80px; display: flex; align-items: center; justify-content: center; overflow: hidden;">
                <img src="${item.item ? item.item.image_url : '/static/images/categories.png'}" style="width: 100%; height: 100%; object-fit: cover;" onerror="this.src='/static/images/categories.png'">
            </div>
            <div>
                <h4 style="margin-bottom: 5px;">${item.item_name}</h4>
                <p style="font-size: 0.8rem; color: var(--text-muted);">₹${item.item_price} / unit</p>
            </div>
            <div style="display: flex; align-items: center; border: 1px solid #ddd; border-radius: 50px; overflow: hidden; width: fit-content;">
                <button onclick="updateQty(${item.id}, ${item.quantity - 1})" style="padding: 5px 10px; border: none; background: #eee; cursor: pointer;">-</button>
                <span style="padding: 5px 15px; font-weight: 700;">${item.quantity}</span>
                <button onclick="updateQty(${item.id}, ${item.quantity + 1})" style="padding: 5px 10px; border: none; background: #eee; cursor: pointer;">+</button>
            </div>
            <div style="font-weight: 700; color: var(--primary-dark);">₹${(item.item_price * item.quantity).toFixed(2)}</div>
            <button onclick="removeItem(${item.id})" style="background: none; border: none; color: #ff4757; cursor: pointer; font-size: 1.2rem;">
                <i class="fas fa-trash-alt"></i>
            </button>
        </div>
    `).join('');
}

function updateSummary(subtotal) {
    const deliveryFee = subtotal >= 500 ? 0 : 50;
    const total = subtotal + deliveryFee;

    document.getElementById('subtotal').textContent = `₹${subtotal.toFixed(2)}`;
    document.getElementById('delivery-fee').textContent = deliveryFee === 0 ? 'FREE' : `₹${deliveryFee.toFixed(2)}`;
    document.getElementById('grand-total').textContent = `₹${total.toFixed(2)}`;
}

async function updateQty(itemId, newQty) {
    try {
        const response = await fetch(`/api/cart/${itemId}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ quantity: newQty })
        });
        if (response.ok) {
            loadCart();
            updateCartBadge();
        }
    } catch (error) {
        console.error('Error updating quantity:', error);
    }
}

async function removeItem(itemId) {
    if (!confirm('Remove this item?')) return;
    try {
        const response = await fetch(`/api/cart/${itemId}`, {
            method: 'DELETE'
        });
        if (response.ok) {
            loadCart();
            updateCartBadge();
            showToast('Item removed');
        }
    } catch (error) {
        console.error('Error removing item:', error);
    }
}

async function handleCheckout(e) {
    e.preventDefault();
    
    const btn = document.getElementById('place-order-btn');
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';

    const orderData = {
        customer_name: document.getElementById('cust-name').value,
        phone: document.getElementById('cust-phone').value,
        address: document.getElementById('cust-address').value,
        payment_method: 'COD'
    };

    try {
        const response = await fetch('/api/orders', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(orderData)
        });
        const result = await response.json();

        if (response.ok) {
            showToast('Order placed successfully!', 'success');
            setTimeout(() => {
                window.location.href = `/order-confirmation/${result.order_id}`;
            }, 1500);
        } else {
            showToast(result.error || 'Failed to place order', 'error');
            btn.disabled = false;
            btn.textContent = 'Place Order (COD)';
        }
    } catch (error) {
        showToast('Network error during checkout', 'error');
        btn.disabled = false;
        btn.textContent = 'Place Order (COD)';
    }
}
