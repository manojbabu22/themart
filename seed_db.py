import os
import django
from decimal import Decimal
from django.utils import timezone
from datetime import timedelta

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'themart.settings') # Ensure this matches your project folder name
django.setup()

# UPDATE 'store' to the actual name of your app if it is different
from store.models import Category, Product 

def seed_data():
    print("Clearing old data...")
    Product.objects.all().delete()
    Category.objects.all().delete()

    print("Creating Categories...")
    cat_names = ['T-Shirts', 'Jacket', 'Watch', 'Hat & Caps', 'Sports', 'Jewellery', 'Cosmetics', 'Party Wear', 'Casual']
    categories = {}
    for name in cat_names:
        categories[name] = Category.objects.create(name=name)

    print("Creating Products...")
    
    # --- New Arrivals (Large Cards) ---
    Product.objects.create(name="Shiny Dress", category=categories['Party Wear'], price=Decimal('95.50'), is_new_arrival=True)
    Product.objects.create(name="Long Dress", category=categories['Party Wear'], price=Decimal('95.50'), is_new_arrival=True)
    Product.objects.create(name="Full Sweater", category=categories['Jacket'], price=Decimal('95.50'), is_new_arrival=True)
    
    # --- New Arrivals (Mini List) ---
    Product.objects.create(name="MEN Yarn Fleece Full", category=categories['Jacket'], price=Decimal('61.00'), original_price=Decimal('81.00'), is_new_arrival=True)
    Product.objects.create(name="Men's Winter Leathers", category=categories['Jacket'], price=Decimal('32.00'), original_price=Decimal('50.00'), is_new_arrival=True)
    Product.objects.create(name="Better Basics French", category=categories['Casual'], price=Decimal('20.00'), original_price=Decimal('30.00'), is_new_arrival=True)

    # --- Trending ---
    Product.objects.create(name="Running & Trekking", category=categories['Sports'], price=Decimal('49.00'), original_price=Decimal('59.00'), is_trending=True)
    Product.objects.create(name="Trekking & Running", category=categories['Sports'], price=Decimal('78.00'), original_price=Decimal('96.00'), is_trending=True)
    Product.objects.create(name="Sports Claw Women", category=categories['Sports'], price=Decimal('54.00'), original_price=Decimal('65.00'), is_trending=True)

    # --- Top Rated (Using your 'rating' field) ---
    Product.objects.create(name="Platinum Zircon CI", category=categories['Jewellery'], price=Decimal('62.00'), original_price=Decimal('65.00'), rating=Decimal('5.0'), review_count=120)
    Product.objects.create(name="Smart Watch Violet", category=categories['Watch'], price=Decimal('58.00'), original_price=Decimal('70.00'), rating=Decimal('4.9'), review_count=85)
    Product.objects.create(name="Shampoo Conditioner", category=categories['Cosmetics'], price=Decimal('20.00'), original_price=Decimal('30.00'), rating=Decimal('4.8'), review_count=300)

    # --- Deal of the Day ---
    deal_time = timezone.now() + timedelta(days=26, hours=12, minutes=54) # Sets expiration to match your UI
    Product.objects.create(
        name="SHAMPOO, CONDITIONER & FACEWASH", 
        category=categories['Cosmetics'], 
        price=Decimal('150.00'), 
        original_price=Decimal('200.00'),
        description="Lorem ipsum dolor sit amet consectetur. Lorem ipsum dolor sit amet consectetur. Lorem ipsum dolor",
        is_deal_of_day=True,
        deal_expires=deal_time
    )

    # --- New Products (4 Columns - Using is_hot_offer for "Sale" badges) ---
    Product.objects.create(name="Pure Garment Dyed Cotton Shirt", category=categories['Casual'], price=Decimal('45.00'), original_price=Decimal('56.00'), is_hot_offer=True)
    Product.objects.create(name="Black Floral Wrap Midi Skirt", category=categories['Casual'], price=Decimal('25.00'), original_price=Decimal('35.00'), is_new_arrival=True)
    Product.objects.create(name="Casual Men's Brown Shoes", category=categories['Casual'], price=Decimal('58.00'), original_price=Decimal('65.00'))
    Product.objects.create(name="Pocket Watch Leather", category=categories['Watch'], price=Decimal('70.00'), original_price=Decimal('86.00'), is_hot_offer=True)

    print("Database successfully seeded!")

if __name__ == '__main__':
    seed_data()