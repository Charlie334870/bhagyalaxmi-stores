/**
 * Subscription Page Logic
 */

document.addEventListener('DOMContentLoaded', () => {
    const subBtns = document.querySelectorAll('.sub-add-btn');
    subBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const planId = btn.getAttribute('data-id');
            addSubscriptionToCart(planId);
        });
    });
});
