"""
Bhagya Lakshmi Rice Stores — Seed Data
Run this script to populate the database with demo products and subscription plans.
Usage: python seed_data.py
"""

from app import app
from models import db, Product, Subscription


def seed_products():
    """Seed products across all categories."""
    products = [
        # === RICE ===
        Product(name='Premium Basmati Rice', description='Aged premium basmati rice with extra-long grains. Perfect for biryani and pulao. Sourced from the finest farms in North India.', price=180, sale_price=159, category='Rice', unit='kg', stock=200, is_featured=True),
        Product(name='Sona Masoori Rice', description='Lightweight and aromatic Sona Masoori rice. Ideal for everyday cooking — fluffy and easy to digest.', price=65, sale_price=55, category='Rice', unit='kg', stock=300, is_featured=True),
        Product(name='Kolam Rice', description='Popular medium-grain rice variety. Great for daily meals, idli, and dosa batter.', price=52, sale_price=None, category='Rice', unit='kg', stock=250, is_featured=False),
        Product(name='Brown Rice (Organic)', description='100% organic brown rice rich in fiber and nutrients. A healthier choice for the whole family.', price=120, sale_price=99, category='Rice', unit='kg', stock=100, is_featured=True),
        Product(name='Ponni Boiled Rice', description='Traditional hand-pounded ponni rice, boiled and processed. Excellent taste and texture.', price=58, sale_price=None, category='Rice', unit='kg', stock=200, is_featured=False),
        Product(name='Idly Rice', description='Short-grain rice specially processed for making soft and fluffy idlies. A South Indian kitchen essential.', price=50, sale_price=45, category='Rice', unit='kg', stock=150, is_featured=False),

        # === PULSES & LENTILS ===
        Product(name='Toor Dal (Arhar)', description='Premium quality toor dal. Clean, polished, and cooks quickly. Staple for sambar and dal fry.', price=140, sale_price=125, category='Pulses & Lentils', unit='kg', stock=200, is_featured=True),
        Product(name='Moong Dal', description='Split yellow moong dal — light, nutritious, and easy to cook. Perfect for khichdi and soups.', price=130, sale_price=None, category='Pulses & Lentils', unit='kg', stock=180, is_featured=False),
        Product(name='Chana Dal', description='High-protein chana dal with rich, nutty flavor. Great for dal, sundal, and sweets.', price=95, sale_price=85, category='Pulses & Lentils', unit='kg', stock=200, is_featured=False),
        Product(name='Urad Dal (Black)', description='Whole black urad dal for making rich dal makhani and vadas. High in iron and protein.', price=150, sale_price=135, category='Pulses & Lentils', unit='kg', stock=120, is_featured=True),
        Product(name='Masoor Dal (Red Lentils)', description='Quick-cooking masoor dal perfect for everyday meals. Mild flavor, high in protein.', price=110, sale_price=None, category='Pulses & Lentils', unit='kg', stock=160, is_featured=False),

        # === COOKING OILS ===
        Product(name='Groundnut Oil (Cold Pressed)', description='Pure cold-pressed groundnut oil. Traditional extraction retains natural flavor and nutrients.', price=220, sale_price=199, category='Cooking Oils', unit='litre', stock=100, is_featured=True),
        Product(name='Sunflower Oil', description='Light and heart-healthy refined sunflower oil. Low in saturated fat, ideal for daily cooking.', price=150, sale_price=135, category='Cooking Oils', unit='litre', stock=150, is_featured=False),
        Product(name='Coconut Oil (Virgin)', description='100% pure virgin coconut oil. Cold-pressed from fresh coconuts. Great for cooking and hair care.', price=280, sale_price=249, category='Cooking Oils', unit='litre', stock=80, is_featured=True),
        Product(name='Mustard Oil', description='Pure kachi ghani mustard oil with strong pungent flavor. Essential for pickles and North Indian dishes.', price=180, sale_price=None, category='Cooking Oils', unit='litre', stock=100, is_featured=False),

        # === SPICES ===
        Product(name='Turmeric Powder', description='Pure and vibrant turmeric powder. Naturally processed, no added colors. Anti-inflammatory superfood.', price=45, sale_price=None, category='Spices', unit='250g', stock=300, is_featured=False),
        Product(name='Red Chilli Powder', description='Medium-hot red chilli powder made from Guntur chillies. Rich color and authentic spice.', price=55, sale_price=48, category='Spices', unit='250g', stock=250, is_featured=True),
        Product(name='Cumin Seeds (Jeera)', description='Whole cumin seeds with intense aroma. Essential tempering spice for Indian cuisine.', price=70, sale_price=None, category='Spices', unit='250g', stock=200, is_featured=False),
        Product(name='Garam Masala', description='Aromatic blend of cinnamon, cardamom, cloves, and more. Adds warmth and depth to any dish.', price=85, sale_price=75, category='Spices', unit='200g', stock=150, is_featured=False),

        # === ATTA & FLOUR ===
        Product(name='Whole Wheat Atta', description='Stone-ground whole wheat flour for soft rotis and chapatis. High fiber, no maida.', price=48, sale_price=42, category='Atta & Flour', unit='kg', stock=250, is_featured=True),
        Product(name='Besan (Gram Flour)', description='Fine-ground chickpea flour for pakoras, besan ladoo, and kadhi. Fresh and aromatic.', price=75, sale_price=None, category='Atta & Flour', unit='kg', stock=180, is_featured=False),
        Product(name='Rava (Sooji)', description='Medium-grain semolina for upma, halwa, and rava dosa. Clean and stone-free.', price=45, sale_price=39, category='Atta & Flour', unit='kg', stock=200, is_featured=False),

        # === SUGAR & JAGGERY ===
        Product(name='Sugar (Refined)', description='Fine-grain white sugar for everyday use. Clean, hygienic packaging.', price=42, sale_price=38, category='Sugar & Jaggery', unit='kg', stock=300, is_featured=False),
        Product(name='Jaggery (Organic)', description='Natural organic jaggery made from sugarcane. Rich in iron and minerals. Chemical-free processing.', price=80, sale_price=69, category='Sugar & Jaggery', unit='kg', stock=120, is_featured=True),
        Product(name='Palm Jaggery', description='Traditional palm jaggery with distinct caramel flavor. Great for sweets and health drinks.', price=120, sale_price=None, category='Sugar & Jaggery', unit='500g', stock=80, is_featured=False),
    ]

    for p in products:
        db.session.add(p)

    db.session.commit()
    print(f"DONE: Seeded {len(products)} products")


def seed_subscriptions():
    """Seed subscription plans."""
    plans = [
        Subscription(
            plan_name='Basic Plan',
            price=999,
            description='Essential monthly groceries for a small family (2-3 members)',
            items_included='5 kg Rice (Sona Masoori), 1 kg Toor Dal, 1 kg Moong Dal, 1 L Sunflower Oil, 500g Sugar, 100g Turmeric, 100g Chilli Powder',
            is_popular=False
        ),
        Subscription(
            plan_name='Standard Plan',
            price=1999,
            description='Complete monthly grocery kit for a medium family (4-5 members)',
            items_included='10 kg Rice (Sona Masoori), 2 kg Toor Dal, 1 kg Moong Dal, 1 kg Chana Dal, 2 L Groundnut Oil, 1 kg Atta, 1 kg Sugar, 250g Turmeric, 250g Chilli Powder, 100g Jeera, 500g Jaggery',
            is_popular=True
        ),
        Subscription(
            plan_name='Premium Plan',
            price=3499,
            description='Premium monthly selection with Basmati rice for a large family (6+ members)',
            items_included='5 kg Basmati Rice, 10 kg Sona Masoori Rice, 3 kg Toor Dal, 2 kg Moong Dal, 1 kg Urad Dal, 2 L Cold-Pressed Groundnut Oil, 1 L Coconut Oil, 2 kg Atta, 1 kg Besan, 1 kg Rava, 2 kg Sugar, 1 kg Jaggery, Full Spice Kit (500g)',
            is_popular=False
        ),
    ]

    for p in plans:
        db.session.add(p)

    db.session.commit()
    print(f"DONE: Seeded {len(plans)} subscription plans")


if __name__ == '__main__':
    with app.app_context():
        db.drop_all()
        db.create_all()
        seed_products()
        seed_subscriptions()
        print("\nSUCCESS: Database seeded successfully!")
