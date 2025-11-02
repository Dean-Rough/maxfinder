"""
Seed sample data for MaxFinder database - Create sample deals for testing
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime, timedelta
from backend.database.connection import SessionLocal
from backend.models.deals import Retailer, Product, Price, Deal
import random

def seed_sample_data():
    """Seed database with sample retailers, products, prices, and deals"""
    db = SessionLocal()

    try:
        print("🌱 Seeding sample data for MaxFinder...")

        # Check if data already exists
        existing_retailers = db.query(Retailer).count()
        if existing_retailers > 0:
            print(f"⚠️  Database already has {existing_retailers} retailers. Skipping seed...")
            return

        # Sample retailers (Tier 1-2)
        retailers_data = [
            {"name": "Size?", "domain": "size.co.uk", "scraper_class": "SizeScraper"},
            {"name": "JD Sports", "domain": "jdsports.co.uk", "scraper_class": "JDSportsScraper"},
            {"name": "Footlocker", "domain": "footlocker.co.uk", "scraper_class": "FootlockerScraper"},
            {"name": "Office", "domain": "office.co.uk", "scraper_class": "OfficeScraper"},
            {"name": "Schuh", "domain": "schuh.co.uk", "scraper_class": "SchuhScraper"},
            {"name": "END Clothing", "domain": "endclothing.com", "scraper_class": "EndClothingScraper"},
            {"name": "Offspring", "domain": "offspring.co.uk", "scraper_class": "OfspringScraper"},
            {"name": "ASOS", "domain": "asos.com", "scraper_class": "AsosScraper"},
        ]

        retailers = []
        for r_data in retailers_data:
            retailer = Retailer(
                name=r_data["name"],
                domain=r_data["domain"],
                scraper_class=r_data["scraper_class"],
                is_active=True,
                created_at=datetime.utcnow()
            )
            db.add(retailer)
            retailers.append(retailer)

        db.commit()
        print(f"✅ Created {len(retailers)} retailers")

        # Sample Air Max 1 products
        products_data = [
            {
                "title": "Nike Air Max 1 '87 White University Red",
                "sku": "DH4059-101",
                "image_url": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=500&h=500&fit=crop",
                "product_url": "#",
                "original_price": 109.99,
                "sale_price": 76.99,
                "sizes": [8, 8.5, 9]
            },
            {
                "title": "Nike Air Max 1 Essential Black White",
                "sku": "537383-077",
                "image_url": "https://images.unsplash.com/photo-1549298916-b41d501d3772?w=500&h=500&fit=crop",
                "product_url": "#",
                "original_price": 94.99,
                "sale_price": 56.99,
                "sizes": [8, 8.5, 9]
            },
            {
                "title": "Nike Air Max 1 Premium Grey Orange",
                "sku": "875844-502",
                "image_url": "https://images.unsplash.com/photo-1606107557195-0e29a4b5b4aa?w=500&h=500&fit=crop",
                "product_url": "#",
                "original_price": 124.99,
                "sale_price": 74.99,
                "sizes": [8, 8.5, 9]
            },
            {
                "title": "Nike Air Max 1 Corduroy Pack Brown",
                "sku": "CD7861-700",
                "image_url": "https://images.unsplash.com/photo-1605348532760-6753d2c43329?w=500&h=500&fit=crop",
                "product_url": "#",
                "original_price": 114.99,
                "sale_price": 68.99,
                "sizes": [8, 9]
            },
            {
                "title": "Nike Air Max 1 Anniversary Aqua",
                "sku": "908375-105",
                "image_url": "https://images.unsplash.com/photo-1595950653106-6c9ebd614d3a?w=500&h=500&fit=crop",
                "product_url": "#",
                "original_price": 129.99,
                "sale_price": 77.99,
                "sizes": [8, 8.5, 9]
            },
            {
                "title": "Nike Air Max 1 Patta Monarch",
                "sku": "DH1348-001",
                "image_url": "https://images.unsplash.com/photo-1584735175315-9d5df23860e6?w=500&h=500&fit=crop",
                "product_url": "#",
                "original_price": 149.99,
                "sale_price": 99.99,
                "sizes": [8.5, 9]
            },
            {
                "title": "Nike Air Max 1 Dark Curry",
                "sku": "875844-702",
                "image_url": "https://images.unsplash.com/photo-1491553895911-0055eca6402d?w=500&h=500&fit=crop",
                "product_url": "#",
                "original_price": 104.99,
                "sale_price": 62.99,
                "sizes": [8, 9]
            },
            {
                "title": "Nike Air Max 1 Black Gum",
                "sku": "AH8145-009",
                "image_url": "https://images.unsplash.com/photo-1560769629-975ec94e6a86?w=500&h=500&fit=crop",
                "product_url": "#",
                "original_price": 99.99,
                "sale_price": 59.99,
                "sizes": [8, 8.5, 9]
            },
        ]

        products_created = []
        print(f"📦 Creating products...")

        for i, p_data in enumerate(products_data):
            # Assign each product to a random retailer
            retailer = random.choice(retailers)

            product = Product(
                title=p_data["title"],
                brand="Nike",
                model="Air Max 1",
                sku=p_data["sku"],
                gender="unisex",
                image_url=p_data["image_url"],
                product_url=p_data["product_url"],
                retailer_id=retailer.id,
                is_active=True,
                created_at=datetime.utcnow() - timedelta(days=random.randint(1, 30))
            )
            db.add(product)
            db.flush()  # Get the product ID

            # Create prices for each available size
            for size in p_data["sizes"]:
                price = Price(
                    product_id=product.id,
                    size_uk=float(size),
                    size_eu=float(size + 33.5),  # UK to EU conversion
                    current_price=p_data["sale_price"],
                    original_price=p_data["original_price"],
                    currency="GBP",
                    in_stock=random.choice([True, True, True, False]),  # 75% in stock
                    stock_level=random.choice(["high", "medium", "low"]),
                    scraped_at=datetime.utcnow()
                )
                db.add(price)

                # Create deal if discount is >= 30%
                discount_pct = ((p_data["original_price"] - p_data["sale_price"]) / p_data["original_price"]) * 100
                if discount_pct >= 30:
                    deal = Deal(
                        product_id=product.id,
                        size_uk=float(size),
                        discount_percentage=round(discount_pct, 1),
                        original_price=p_data["original_price"],
                        deal_price=p_data["sale_price"],
                        savings_amount=p_data["original_price"] - p_data["sale_price"],
                        is_active=True,
                        deal_start=datetime.utcnow() - timedelta(days=random.randint(1, 7)),
                        created_at=datetime.utcnow() - timedelta(days=random.randint(1, 7))
                    )
                    db.add(deal)

            products_created.append(product)

        db.commit()
        print(f"✅ Created {len(products_created)} products with prices and deals")

        # Count total deals
        total_deals = db.query(Deal).count()
        total_products = db.query(Product).count()
        total_retailers = db.query(Retailer).count()

        print("\n" + "="*60)
        print("📊 SEED DATA SUMMARY")
        print("="*60)
        print(f"   Retailers:  {total_retailers}")
        print(f"   Products:   {total_products}")
        print(f"   Deals:      {total_deals}")
        print("="*60)
        print("\n✨ Sample data seeded successfully!")
        print("🚀 You can now start the backend and see real deals!\n")

    except Exception as e:
        print(f"❌ Error seeding data: {e}")
        db.rollback()
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    seed_sample_data()
