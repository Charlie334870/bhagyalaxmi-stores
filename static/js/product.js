/**
 * Product Detail Page Logic
 */

document.addEventListener('DOMContentLoaded', () => {
    const qtyVal = document.getElementById('qty-val');
    const plusBtn = document.getElementById('plus-btn');
    const minusBtn = document.getElementById('minus-btn');
    const addBtn = document.getElementById('add-btn');

    if (plusBtn && minusBtn && qtyVal) {
        plusBtn.addEventListener('click', () => {
            qtyVal.value = parseInt(qtyVal.value) + 1;
        });

        minusBtn.addEventListener('click', () => {
            if (parseInt(qtyVal.value) > 1) {
                qtyVal.value = parseInt(qtyVal.value) - 1;
            }
        });
    }

    if (addBtn) {
        addBtn.addEventListener('click', () => {
            const id = addBtn.getAttribute('data-id');
            const qty = parseInt(qtyVal.value);
            addToCart(id, qty);
        });
    }

    // Related products add to cart listeners
    const relatedBtns = document.querySelectorAll('.add-to-cart-btn');
    relatedBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const id = btn.getAttribute('data-id');
            addToCart(id, 1);
        });
    });
});
