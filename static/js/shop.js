/**
 * Shop Page Logic
 */

let currentFilters = {
    categories: [],
    minPrice: null,
    maxPrice: null,
    inStock: false,
    sort: 'newest'
};

document.addEventListener('DOMContentLoaded', () => {
    // Initial load
    loadProducts();

    // Event Listeners
    document.getElementById('apply-filters').addEventListener('click', () => {
        updateFilters();
        loadProducts();
    });

    document.getElementById('reset-filters').addEventListener('click', () => {
        resetFilters();
        loadProducts();
    });

    document.getElementById('sort-select').addEventListener('change', (e) => {
        currentFilters.sort = e.target.value;
        loadProducts();
    });

    // Check for category in URL
    const urlParams = new URLSearchParams(window.location.search);
    const catParam = urlParams.get('category');
    if (catParam) {
        const checkbox = document.querySelector(`.category-filter[value="${catParam}"]`);
        if (checkbox) {
            checkbox.checked = true;
            updateFilters();
            loadProducts();
        }
    }
});

function updateFilters() {
    const checkedCats = Array.from(document.querySelectorAll('.category-filter:checked')).map(cb => cb.value);
    currentFilters.categories = checkedCats;
    currentFilters.minPrice = document.getElementById('min-price').value || null;
    currentFilters.maxPrice = document.getElementById('max-price').value || null;
    currentFilters.inStock = document.getElementById('stock-filter').checked;
}

function resetFilters() {
    document.querySelectorAll('.category-filter').forEach(cb => cb.checked = false);
    document.getElementById('min-price').value = '';
    document.getElementById('max-price').value = '';
    document.getElementById('stock-filter').checked = false;
    document.getElementById('sort-select').value = 'newest';
    
    currentFilters = {
        categories: [],
        minPrice: null,
        maxPrice: null,
        inStock: false,
        sort: 'newest'
    };
}

async function loadProducts() {
    const list = document.getElementById('product-list');
    const noResults = document.getElementById('no-results');
    const title = document.getElementById('results-title');

    // Build Query String
    let url = '/api/products?';
    if (currentFilters.categories.length > 0) url += `category=${currentFilters.categories[0]}&`; // API currently handles one for simplicity
    if (currentFilters.minPrice) url += `min_price=${currentFilters.minPrice}&`;
    if (currentFilters.maxPrice) url += `max_price=${currentFilters.maxPrice}&`;
    if (currentFilters.inStock) url += `in_stock=1&`;
    url += `sort=${currentFilters.sort}`;

    try {
        const response = await fetch(url);
        const products = await response.json();

        if (products.length === 0) {
            list.innerHTML = '';
            noResults.style.display = 'block';
            title.textContent = 'No Products Found';
        } else {
            noResults.style.display = 'none';
            title.textContent = currentFilters.categories.length > 0 ? currentFilters.categories[0] : 'All Products';
            
            list.innerHTML = products.map(p => `
                <div class="product-card">
                    ${p.sale_price ? `<span class="badge-sale">Save ₹${Math.round(p.price - p.sale_price)}</span>` : ''}
                    <div class="product-image">
                        <img src="${p.image_url}" alt="${p.name}" onerror="this.src='/static/images/categories.png'">
                    </div>
                    <div class="product-info">
                        <span class="product-cat">${p.category}</span>
                        <h3 class="product-name"><a href="/product/${p.id}">${p.name}</a></h3>
                        <div class="product-price">
                            <span class="price-now">₹${p.sale_price || p.price}</span>
                            ${p.sale_price ? `<span class="price-old">₹${p.price}</span>` : ''}
                            <span style="font-size: 0.8rem; color: #777;">/ ${p.unit}</span>
                        </div>
                        <button class="btn btn-primary shop-add-btn" data-id="${p.id}" style="width: 100%;">
                            Add to Cart
                        </button>
                    </div>
                </div>
            `).join('');

            // Add Listeners to new buttons
            document.querySelectorAll('.shop-add-btn').forEach(btn => {
                btn.addEventListener('click', (e) => {
                    const id = btn.getAttribute('data-id');
                    addToCart(id, 1);
                });
            });
        }
    } catch (error) {
        console.error('Error loading products:', error);
    }
}
