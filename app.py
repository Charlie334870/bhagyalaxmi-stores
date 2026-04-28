"""
Bhagya Lakshmi Rice Stores — Flask Application
Main application with page routes and REST API endpoints.
"""

import os
import uuid
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from models import db, Product, CartItem, Order, OrderItem, Subscription

# ─── App Configuration ───────────────────────────────────────────────
app = Flask(__name__)
app.config['SECRET_KEY'] = 'bhagyalakshmi-secret-key-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()


# ─── Helpers ──────────────────────────────────────────────────────────
def get_session_id():
    """Get or create a unique session ID for cart tracking."""
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
    return session['session_id']


def get_cart_count():
    """Get total items in cart for the current session."""
    sid = get_session_id()
    items = CartItem.query.filter_by(session_id=sid).all()
    return sum(item.quantity for item in items)


@app.context_processor
def inject_cart_count():
    """Make cart_count available to all templates."""
    return dict(cart_count=get_cart_count())


# ═══════════════════════════════════════════════════════════════════════
#  PAGE ROUTES
# ═══════════════════════════════════════════════════════════════════════

@app.route('/')
def home():
    """Home page with featured products and categories."""
    featured = Product.query.filter_by(is_featured=True).limit(8).all()
    categories = db.session.query(Product.category).distinct().all()
    categories = [c[0] for c in categories]
    return render_template('index.html', featured=featured, categories=categories)


@app.route('/shop')
def shop():
    """Shop page with product listing."""
    categories = db.session.query(Product.category).distinct().all()
    categories = [c[0] for c in categories]
    return render_template('shop.html', categories=categories)


@app.route('/product/<int:product_id>')
def product_detail(product_id):
    """Single product detail page."""
    product = Product.query.get_or_404(product_id)
    related = Product.query.filter(
        Product.category == product.category,
        Product.id != product.id
    ).limit(4).all()
    return render_template('product.html', product=product, related=related)


@app.route('/cart')
def cart_page():
    """Cart and checkout page."""
    return render_template('cart.html')


@app.route('/subscriptions')
def subscriptions_page():
    """Subscription plans page."""
    plans = Subscription.query.all()
    return render_template('subscriptions.html', plans=plans)


@app.route('/order-confirmation/<int:order_id>')
def order_confirmation(order_id):
    """Order confirmation page."""
    order = Order.query.get_or_404(order_id)
    return render_template('order_confirmation.html', order=order)


@app.route('/admin')
def admin_panel():
    """Admin panel for managing products and orders."""
    return render_template('admin.html')


# ═══════════════════════════════════════════════════════════════════════
#  PRODUCTS API
# ═══════════════════════════════════════════════════════════════════════

@app.route('/api/products', methods=['GET'])
def api_get_products():
    """Get products with optional filters."""
    category = request.args.get('category')
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    in_stock = request.args.get('in_stock', type=int)
    sort = request.args.get('sort', 'newest')
    search = request.args.get('q', '')

    query = Product.query

    if category:
        query = query.filter(Product.category == category)
    if min_price is not None:
        query = query.filter(Product.price >= min_price)
    if max_price is not None:
        query = query.filter(Product.price <= max_price)
    if in_stock:
        query = query.filter(Product.stock > 0)
    if search:
        query = query.filter(Product.name.ilike(f'%{search}%'))

    # Sorting
    if sort == 'price_low':
        query = query.order_by(Product.price.asc())
    elif sort == 'price_high':
        query = query.order_by(Product.price.desc())
    elif sort == 'name':
        query = query.order_by(Product.name.asc())
    else:
        query = query.order_by(Product.created_at.desc())

    products = query.all()
    return jsonify([p.to_dict() for p in products])


@app.route('/api/products/<int:product_id>', methods=['GET'])
def api_get_product(product_id):
    """Get single product."""
    product = Product.query.get_or_404(product_id)
    return jsonify(product.to_dict())


@app.route('/api/products', methods=['POST'])
def api_create_product():
    """Create a new product (Admin)."""
    data = request.get_json()
    product = Product(
        name=data['name'],
        description=data.get('description', ''),
        price=float(data['price']),
        sale_price=float(data['sale_price']) if data.get('sale_price') else None,
        category=data['category'],
        image_url=data.get('image_url', '/static/images/default-product.png'),
        stock=int(data.get('stock', 100)),
        unit=data.get('unit', 'kg'),
        is_featured=bool(data.get('is_featured', False))
    )
    db.session.add(product)
    db.session.commit()
    return jsonify(product.to_dict()), 201


@app.route('/api/products/<int:product_id>', methods=['PUT'])
def api_update_product(product_id):
    """Update a product (Admin)."""
    product = Product.query.get_or_404(product_id)
    data = request.get_json()

    product.name = data.get('name', product.name)
    product.description = data.get('description', product.description)
    product.price = float(data.get('price', product.price))
    product.sale_price = float(data['sale_price']) if data.get('sale_price') else None
    product.category = data.get('category', product.category)
    product.image_url = data.get('image_url', product.image_url)
    product.stock = int(data.get('stock', product.stock))
    product.unit = data.get('unit', product.unit)
    product.is_featured = bool(data.get('is_featured', product.is_featured))

    db.session.commit()
    return jsonify(product.to_dict())


@app.route('/api/products/<int:product_id>', methods=['DELETE'])
def api_delete_product(product_id):
    """Delete a product (Admin)."""
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    return jsonify({'message': 'Product deleted'}), 200


# ═══════════════════════════════════════════════════════════════════════
#  CART API
# ═══════════════════════════════════════════════════════════════════════

@app.route('/api/cart', methods=['GET'])
def api_get_cart():
    """Get cart items for current session."""
    sid = get_session_id()
    items = CartItem.query.filter_by(session_id=sid).all()
    cart_data = [item.to_dict() for item in items]
    total = sum(
        (item.get('item_price', 0) * item.get('quantity', 1))
        for item in cart_data
    )
    return jsonify({'items': cart_data, 'total': round(total, 2), 'count': len(items)})


@app.route('/api/cart', methods=['POST'])
def api_add_to_cart():
    """Add item to cart."""
    sid = get_session_id()
    data = request.get_json()

    is_subscription = data.get('is_subscription', False)

    if is_subscription:
        subscription_id = data.get('subscription_id')
        # Check if already in cart
        existing = CartItem.query.filter_by(
            session_id=sid, subscription_id=subscription_id, is_subscription=True
        ).first()
        if existing:
            return jsonify({'message': 'Subscription already in cart'}), 200

        item = CartItem(
            session_id=sid,
            subscription_id=subscription_id,
            quantity=1,
            is_subscription=True
        )
    else:
        product_id = data.get('product_id')
        quantity = data.get('quantity', 1)

        # Check if product already in cart
        existing = CartItem.query.filter_by(
            session_id=sid, product_id=product_id, is_subscription=False
        ).first()

        if existing:
            existing.quantity += quantity
            db.session.commit()
            return jsonify({'message': 'Cart updated', 'cart_count': get_cart_count()}), 200

        item = CartItem(
            session_id=sid,
            product_id=product_id,
            quantity=quantity,
            is_subscription=False
        )

    db.session.add(item)
    db.session.commit()
    return jsonify({'message': 'Added to cart', 'cart_count': get_cart_count()}), 201


@app.route('/api/cart/<int:item_id>', methods=['PUT'])
def api_update_cart(item_id):
    """Update cart item quantity."""
    item = CartItem.query.get_or_404(item_id)
    data = request.get_json()
    quantity = data.get('quantity', 1)

    if quantity <= 0:
        db.session.delete(item)
        db.session.commit()
        return jsonify({'message': 'Item removed', 'cart_count': get_cart_count()})

    item.quantity = quantity
    db.session.commit()
    return jsonify({'message': 'Cart updated', 'cart_count': get_cart_count()})


@app.route('/api/cart/<int:item_id>', methods=['DELETE'])
def api_delete_cart_item(item_id):
    """Remove item from cart."""
    item = CartItem.query.get_or_404(item_id)
    db.session.delete(item)
    db.session.commit()
    return jsonify({'message': 'Item removed', 'cart_count': get_cart_count()})


# ═══════════════════════════════════════════════════════════════════════
#  ORDERS API
# ═══════════════════════════════════════════════════════════════════════

@app.route('/api/orders', methods=['POST'])
def api_create_order():
    """Place an order from cart items."""
    sid = get_session_id()
    data = request.get_json()

    cart_items = CartItem.query.filter_by(session_id=sid).all()
    if not cart_items:
        return jsonify({'error': 'Cart is empty'}), 400

    # Calculate total
    total = 0
    order_items = []
    for ci in cart_items:
        if ci.is_subscription and ci.subscription:
            price = ci.subscription.price
            name = ci.subscription.plan_name + ' (Monthly Subscription)'
        elif ci.product:
            price = ci.product.sale_price or ci.product.price
            name = ci.product.name
        else:
            continue

        line_total = price * ci.quantity
        total += line_total
        order_items.append(OrderItem(
            product_id=ci.product_id,
            quantity=ci.quantity,
            price=price,
            item_name=name,
            is_subscription=ci.is_subscription
        ))

    order = Order(
        customer_name=data['customer_name'],
        phone=data['phone'],
        address=data['address'],
        payment_method=data.get('payment_method', 'COD'),
        total=round(total, 2),
        items=order_items
    )

    db.session.add(order)

    # Clear cart
    for ci in cart_items:
        db.session.delete(ci)

    db.session.commit()
    return jsonify({'message': 'Order placed!', 'order_id': order.id, 'total': order.total}), 201


@app.route('/api/orders', methods=['GET'])
def api_get_orders():
    """Get all orders (Admin)."""
    orders = Order.query.order_by(Order.created_at.desc()).all()
    return jsonify([o.to_dict() for o in orders])


@app.route('/api/orders/<int:order_id>', methods=['GET'])
def api_get_order(order_id):
    """Get single order."""
    order = Order.query.get_or_404(order_id)
    return jsonify(order.to_dict())


@app.route('/api/orders/<int:order_id>/status', methods=['PUT'])
def api_update_order_status(order_id):
    """Update order status (Admin)."""
    order = Order.query.get_or_404(order_id)
    data = request.get_json()
    order.status = data.get('status', order.status)
    db.session.commit()
    return jsonify(order.to_dict())


# ═══════════════════════════════════════════════════════════════════════
#  SEARCH & ANALYTICS API
# ═══════════════════════════════════════════════════════════════════════

@app.route('/api/search')
def api_search():
    """Search products by name."""
    q = request.args.get('q', '')
    if not q:
        return jsonify([])
    products = Product.query.filter(Product.name.ilike(f'%{q}%')).limit(10).all()
    return jsonify([p.to_dict() for p in products])


@app.route('/api/subscriptions', methods=['GET'])
def api_get_subscriptions():
    """Get all subscription plans."""
    plans = Subscription.query.all()
    return jsonify([p.to_dict() for p in plans])


@app.route('/api/analytics/top-products')
def api_top_products():
    """Get top selling products."""
    from sqlalchemy import func
    results = db.session.query(
        OrderItem.item_name,
        func.sum(OrderItem.quantity).label('total_sold'),
        func.sum(OrderItem.price * OrderItem.quantity).label('revenue')
    ).group_by(OrderItem.item_name).order_by(
        func.sum(OrderItem.quantity).desc()
    ).limit(5).all()

    return jsonify([{
        'name': r[0],
        'total_sold': int(r[1]),
        'revenue': round(float(r[2]), 2)
    } for r in results])


# ═══════════════════════════════════════════════════════════════════════
#  RUN
# ═══════════════════════════════════════════════════════════════════════

if __name__ == '__main__':
    app.run(debug=True, port=5000)
