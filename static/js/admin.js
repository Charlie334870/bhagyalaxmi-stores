/**
 * Admin Panel Logic
 */

document.addEventListener('DOMContentLoaded', () => {
    // Tab switching
    const navItems = document.querySelectorAll('.admin-nav-item');
    navItems.forEach(item => {
        item.addEventListener('click', () => {
            const tab = item.getAttribute('data-tab');
            
            // UI Update
            navItems.forEach(i => i.classList.remove('active'));
            item.classList.add('active');
            
            // Content Update
            document.getElementById('orders-tab').style.display = tab === 'orders' ? 'block' : 'none';
            document.getElementById('products-tab').style.display = tab === 'products' ? 'block' : 'none';
            document.getElementById('analytics-tab').style.display = tab === 'analytics' ? 'block' : 'none';
            
            // Load Data
            if (tab === 'orders') loadOrders();
            if (tab === 'products') loadProducts();
            if (tab === 'analytics') loadAnalytics();
        });
    });

    // Initial Load
    loadOrders();

    // Modal Control
    const modal = document.getElementById('product-modal');
    document.getElementById('add-product-btn').addEventListener('click', () => {
        document.getElementById('modal-title').textContent = 'Add New Product';
        document.getElementById('product-form').reset();
        document.getElementById('edit-product-id').value = '';
        modal.style.display = 'flex';
    });

    document.getElementById('close-modal').addEventListener('click', () => {
        modal.style.display = 'none';
    });

    // Product Form Submit
    document.getElementById('product-form').addEventListener('submit', handleProductSubmit);
});

async function loadOrders() {
    try {
        const response = await fetch('/api/orders');
        const orders = await response.json();
        const tbody = document.getElementById('orders-tbody');
        
        tbody.innerHTML = orders.map(o => `
            <tr>
                <td>#${o.id}</td>
                <td><strong>${o.customer_name}</strong></td>
                <td>${o.phone}</td>
                <td>₹${o.total}</td>
                <td><span class="status-badge status-${o.status.toLowerCase()}">${o.status}</span></td>
                <td>${new Date(o.created_at).toLocaleDateString()}</td>
                <td>
                    <button onclick="viewOrderDetails(${o.id})" class="btn btn-outline" style="padding: 5px 10px; font-size: 0.8rem;">View</button>
                    <select onchange="updateOrderStatus(${o.id}, this.value)" style="margin-left: 5px; padding: 5px; border-radius: 5px;">
                        <option value="Pending" ${o.status === 'Pending' ? 'selected' : ''}>Pending</option>
                        <option value="Shipped" ${o.status === 'Shipped' ? 'selected' : ''}>Shipped</option>
                        <option value="Delivered" ${o.status === 'Delivered' ? 'selected' : ''}>Delivered</option>
                    </select>
                </td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading orders:', error);
    }
}

async function loadProducts() {
    try {
        const response = await fetch('/api/products');
        const products = await response.json();
        const tbody = document.getElementById('products-tbody');
        
        tbody.innerHTML = products.map(p => `
            <tr>
                <td>
                    <div style="display: flex; align-items: center; gap: 10px;">
                        <img src="${p.image_url}" style="width: 40px; height: 40px; border-radius: 5px; object-fit: cover;" onerror="this.src='/static/images/categories.png'">
                        <strong>${p.name}</strong>
                    </div>
                </td>
                <td>${p.category}</td>
                <td>₹${p.sale_price || p.price} / ${p.unit}</td>
                <td>${p.stock}</td>
                <td>
                    <button onclick="editProduct(${p.id})" style="color: var(--primary-color); background: none; border: none; cursor: pointer; margin-right: 15px;"><i class="fas fa-edit"></i></button>
                    <button onclick="deleteProduct(${p.id})" style="color: #ff4757; background: none; border: none; cursor: pointer;"><i class="fas fa-trash-alt"></i></button>
                </td>
            </tr>
        `).join('');
    } catch (error) {
        console.error('Error loading products:', error);
    }
}

async function handleProductSubmit(e) {
    e.preventDefault();
    const id = document.getElementById('edit-product-id').value;
    const isEdit = id !== '';
    
    const data = {
        name: document.getElementById('prod-name').value,
        category: document.getElementById('prod-cat').value,
        unit: document.getElementById('prod-unit').value,
        price: document.getElementById('prod-price').value,
        sale_price: document.getElementById('prod-sale-price').value || null,
        stock: document.getElementById('prod-stock').value,
        is_featured: document.getElementById('prod-featured').checked,
        description: document.getElementById('prod-desc').value
    };

    try {
        const url = isEdit ? `/api/products/${id}` : '/api/products';
        const method = isEdit ? 'PUT' : 'POST';
        
        const response = await fetch(url, {
            method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });

        if (response.ok) {
            showToast(isEdit ? 'Product updated' : 'Product added');
            document.getElementById('product-modal').style.display = 'none';
            loadProducts();
        }
    } catch (error) {
        showToast('Error saving product', 'error');
    }
}

async function editProduct(id) {
    try {
        const response = await fetch(`/api/products/${id}`);
        const p = await response.json();
        
        document.getElementById('modal-title').textContent = 'Edit Product';
        document.getElementById('edit-product-id').value = p.id;
        document.getElementById('prod-name').value = p.name;
        document.getElementById('prod-cat').value = p.category;
        document.getElementById('prod-unit').value = p.unit;
        document.getElementById('prod-price').value = p.price;
        document.getElementById('prod-sale-price').value = p.sale_price || '';
        document.getElementById('prod-stock').value = p.stock;
        document.getElementById('prod-featured').checked = p.is_featured;
        document.getElementById('prod-desc').value = p.description;
        
        document.getElementById('product-modal').style.display = 'flex';
    } catch (error) {
        console.error('Error fetching product for edit:', error);
    }
}

async function deleteProduct(id) {
    if (!confirm('Are you sure you want to delete this product?')) return;
    try {
        const response = await fetch(`/api/products/${id}`, { method: 'DELETE' });
        if (response.ok) {
            showToast('Product deleted');
            loadProducts();
        }
    } catch (error) {
        showToast('Error deleting product', 'error');
    }
}

async function updateOrderStatus(id, newStatus) {
    try {
        const response = await fetch(`/api/orders/${id}/status`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ status: newStatus })
        });
        if (response.ok) {
            showToast(`Order status updated to ${newStatus}`);
            loadOrders();
        }
    } catch (error) {
        showToast('Error updating status', 'error');
    }
}

async function viewOrderDetails(id) {
    try {
        const response = await fetch(`/api/orders/${id}`);
        const o = await response.json();
        
        const modal = document.getElementById('order-modal');
        const content = document.getElementById('order-details-content');
        
        content.innerHTML = `
            <div style="margin-bottom: 20px;">
                <p><strong>Customer:</strong> ${o.customer_name}</p>
                <p><strong>Phone:</strong> ${o.phone}</p>
                <p><strong>Address:</strong> ${o.address}</p>
            </div>
            <div style="border-top: 1px solid #eee; padding-top: 20px;">
                <h4 style="margin-bottom: 10px;">Items Ordered:</h4>
                <ul style="list-style: none; padding: 0;">
                    ${o.items.map(item => `
                        <li style="display: flex; justify-content: space-between; margin-bottom: 8px;">
                            <span>${item.quantity}x ${item.item_name}</span>
                            <span>₹${(item.price * item.quantity).toFixed(2)}</span>
                        </li>
                    `).join('')}
                </ul>
                <div style="border-top: 2px solid #f8f9fa; margin-top: 15px; padding-top: 10px; display: flex; justify-content: space-between; font-weight: 800;">
                    <span>Grand Total</span>
                    <span>₹${o.total}</span>
                </div>
            </div>
        `;
        
        modal.style.display = 'flex';
        document.getElementById('close-order-modal').onclick = () => modal.style.display = 'none';
    } catch (error) {
        console.error('Error viewing order details:', error);
    }
}

async function loadAnalytics() {
    try {
        const response = await fetch('/api/analytics/top-products');
        const data = await response.json();
        
        const chart = document.getElementById('top-products-chart');
        let totalRev = 0;
        
        if (data.length === 0) {
            chart.innerHTML = '<p style="text-align: center; color: #999;">No sales data yet.</p>';
        } else {
            const maxSold = Math.max(...data.map(p => p.total_sold));
            chart.innerHTML = data.map(p => {
                totalRev += p.revenue;
                const width = (p.total_sold / maxSold) * 100;
                return `
                    <div style="margin-bottom: 15px;">
                        <div style="display: flex; justify-content: space-between; font-size: 0.85rem; margin-bottom: 5px;">
                            <span>${p.name}</span>
                            <span>${p.total_sold} units</span>
                        </div>
                        <div style="height: 10px; background: #eee; border-radius: 5px; overflow: hidden;">
                            <div style="height: 100%; width: ${width}%; background: var(--primary-color);"></div>
                        </div>
                    </div>
                `;
            }).join('');
        }
        
        document.getElementById('total-revenue').textContent = `₹${totalRev.toFixed(2)}`;
    } catch (error) {
        console.error('Error loading analytics:', error);
    }
}
