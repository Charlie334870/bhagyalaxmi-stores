"""
Bhagya Lakshmi Rice Stores — Database Models
SQLAlchemy ORM models for products, cart, orders, and subscriptions.
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class Product(db.Model):
    """Product model for all grocery items."""
    __tablename__ = 'products'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default='')
    price = db.Column(db.Float, nullable=False)
    sale_price = db.Column(db.Float, nullable=True)
    category = db.Column(db.String(100), nullable=False)
    image_url = db.Column(db.String(500), default='/static/images/default-product.png')
    stock = db.Column(db.Integer, default=100)
    unit = db.Column(db.String(50), default='kg')
    is_featured = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'price': self.price,
            'sale_price': self.sale_price,
            'category': self.category,
            'image_url': self.image_url,
            'stock': self.stock,
            'unit': self.unit,
            'is_featured': self.is_featured,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class CartItem(db.Model):
    """Session-based cart items."""
    __tablename__ = 'cart_items'

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(100), nullable=False, index=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=True)
    quantity = db.Column(db.Integer, default=1)
    # For subscription items
    is_subscription = db.Column(db.Boolean, default=False)
    subscription_id = db.Column(db.Integer, db.ForeignKey('subscriptions.id'), nullable=True)

    product = db.relationship('Product', backref='cart_items')
    subscription = db.relationship('Subscription', backref='cart_items')

    def to_dict(self):
        data = {
            'id': self.id,
            'session_id': self.session_id,
            'quantity': self.quantity,
            'is_subscription': self.is_subscription,
        }
        if self.is_subscription and self.subscription:
            data['item'] = self.subscription.to_dict()
            data['item_name'] = self.subscription.plan_name
            data['item_price'] = self.subscription.price
        elif self.product:
            data['item'] = self.product.to_dict()
            data['item_name'] = self.product.name
            data['item_price'] = self.product.sale_price or self.product.price
        return data


class Order(db.Model):
    """Customer orders."""
    __tablename__ = 'orders'

    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(200), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    address = db.Column(db.Text, nullable=False)
    payment_method = db.Column(db.String(50), default='COD')
    status = db.Column(db.String(50), default='Pending')
    total = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    items = db.relationship('OrderItem', backref='order', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'customer_name': self.customer_name,
            'phone': self.phone,
            'address': self.address,
            'payment_method': self.payment_method,
            'status': self.status,
            'total': self.total,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'items': [item.to_dict() for item in self.items]
        }


class OrderItem(db.Model):
    """Individual items within an order."""
    __tablename__ = 'order_items'

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=True)
    quantity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False)
    item_name = db.Column(db.String(200), default='')
    is_subscription = db.Column(db.Boolean, default=False)

    product = db.relationship('Product')

    def to_dict(self):
        return {
            'id': self.id,
            'order_id': self.order_id,
            'product_id': self.product_id,
            'quantity': self.quantity,
            'price': self.price,
            'item_name': self.item_name or (self.product.name if self.product else 'Unknown'),
            'is_subscription': self.is_subscription
        }


class Subscription(db.Model):
    """Monthly grocery subscription plans."""
    __tablename__ = 'subscriptions'

    id = db.Column(db.Integer, primary_key=True)
    plan_name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text, default='')
    items_included = db.Column(db.Text, default='')  # JSON string of included items
    is_popular = db.Column(db.Boolean, default=False)

    def to_dict(self):
        return {
            'id': self.id,
            'plan_name': self.plan_name,
            'price': self.price,
            'description': self.description,
            'items_included': self.items_included,
            'is_popular': self.is_popular
        }
