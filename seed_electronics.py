import os
import django
import requests
from django.core.files.base import ContentFile

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'themart.settings')
django.setup()

from store.models import Category, Product, ProductImage, PromoBanner

def download_image(url, filename):
    """Helper function to download an image from a URL and format it for Django"""
    print(f"  -> Fetching image: {filename}...")
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            return ContentFile(response.content, name=filename)
    except Exception as e:
        print(f"  -> Failed to download {url}: {e}")
    return None

def seed_data():
    print("🧹 Clearing old electronics data...")
    Category.objects.filter(name__in=[
        'Laptops', 'Cell Phones', 'Gaming & VR', 'Cameras', 
        'Tablets', 'Sounds', 'Networking', 'Office', 'Accessories'
    ]).delete()
    PromoBanner.objects.all().delete()

    print("📁 Creating Categories...")
    cats = {
        'laptops': Category.objects.create(name='Laptops', slug='laptops'),
        'phones': Category.objects.create(name='Cell Phones', slug='cellphones'),
        'tablets': Category.objects.create(name='Tablets', slug='tablets'),
        'gaming': Category.objects.create(name='Gaming & VR', slug='gaming'),
        'cameras': Category.objects.create(name='Cameras', slug='cameras'),
        'sounds': Category.objects.create(name='Sounds', slug='sounds'),
        'networking': Category.objects.create(name='Networking', slug='networking'),
        'office': Category.objects.create(name='Office', slug='office'),
        'accessories': Category.objects.create(name='Accessories', slug='accessories'),
    }

    print("📦 Creating Products (This might take a minute to download images)...")
    
    products_data = [
        # --- DEAL OF THE DAY ---
        {
            'name': 'Xioma Redmi Note 11 Pro 256GB 2023, Black Smartphone',
            'category': cats['phones'], 'price': 569.00, 'original_price': 759.00,
            'description': 'Intel LGA 1700 Socket: Supports 13th & 12th Gen Intel Core.<br>DDR5 Compatible: 4*SMD DIMMs with XMP 3.0 Memory.',
            'is_deal_of_day': True, 'rating': 4.8, 'review_count': 12, 'stock': 75,
            'image_url': 'https://loremflickr.com/600/800/smartphone,black'
        },
        
        # --- LAPTOPS & COMPUTERS ---
        {
            'name': 'Pineapple Macbook Pro 2022 M1 / 512 GB',
            'category': cats['laptops'], 'price': 579.00, 'original_price': None,
            'is_new_arrival': True, 'is_best_seller': True, 'rating': 4.9, 'review_count': 152,
            'image_url': 'https://loremflickr.com/600/600/macbook'
        },
        {
            'name': 'Microte Surface 2.0 Laptop 16GB RAM',
            'category': cats['laptops'], 'price': 979.00, 'original_price': 1100.00,
            'is_best_seller': True, 'rating': 4.5, 'review_count': 45,
            'image_url': 'https://loremflickr.com/600/600/laptop'
        },
        {
            'name': 'aMoc All-in-one Computer M1',
            'category': cats['laptops'], 'price': 1729.00, 'original_price': 1999.00,
            'is_best_seller': True, 'rating': 4.7, 'review_count': 8,
            'image_url': 'https://loremflickr.com/600/600/imac'
        },
        {
            'name': 'Laptop Office Alpha Ultra S5 128GB 2022',
            'category': cats['laptops'], 'price': 1729.00, 'original_price': None,
            'rating': 4.6, 'review_count': 8,
            'image_url': 'https://loremflickr.com/600/600/laptop,silver'
        },

        # --- CELL PHONES & TABLETS ---
        {
            'name': 'OPod Pro 12.9 Inch M1 2023, 64GB + Wifi',
            'category': cats['tablets'], 'price': 659.00, 'original_price': 759.00,
            'is_best_seller': True, 'rating': 4.7, 'review_count': 5,
            'image_url': 'https://loremflickr.com/600/600/ipad'
        },
        {
            'name': 'SROK Smart Phone 128GB, Oled Retina',
            'category': cats['phones'], 'price': 579.00, 'original_price': 779.00,
            'is_hot_offer': True, 'rating': 4.2, 'review_count': 152,
            'image_url': 'https://loremflickr.com/600/600/iphone'
        },
        {
            'name': 'aPod Pro Tablet 2023 LTE + Wifi',
            'category': cats['tablets'], 'price': 979.00, 'original_price': 1259.00,
            'is_new_arrival': True, 'rating': 4.8, 'review_count': 12,
            'image_url': 'https://loremflickr.com/600/600/tablet'
        },
        {
            'name': 'Xiaomoi Redmi Note 5, 64GB',
            'category': cats['phones'], 'price': 1239.00, 'original_price': 1619.00,
            'is_hot_offer': True, 'rating': 4.1, 'review_count': 9,
            'image_url': 'https://loremflickr.com/600/600/android'
        },

        # --- AUDIOS & SOUNDS ---
        {
            'name': 'BOSO 2 Wireless On Ear Headphone',
            'category': cats['sounds'], 'price': 359.00, 'original_price': 558.00,
            'is_best_seller': True, 'rating': 4.8, 'review_count': 152,
            'image_url': 'https://loremflickr.com/600/600/headphones,white'
        },
        {
            'name': 'C&O Bluetooth Speaker',
            'category': cats['sounds'], 'price': 979.00, 'original_price': None,
            'is_new_arrival': True, 'rating': 4.7, 'review_count': 128,
            'image_url': 'https://loremflickr.com/600/600/speaker,audio'
        },
        {
            'name': 'Wireless Noise Cancelling Earbuds',
            'category': cats['sounds'], 'price': 149.00, 'original_price': 199.00,
            'rating': 4.5, 'review_count': 89,
            'image_url': 'https://loremflickr.com/600/600/earbuds'
        },

        # --- GAMING ---
        {
            'name': 'Zumac Steel Computer Case Mid Tower',
            'category': cats['gaming'], 'price': 129.00, 'original_price': None,
            'is_new_arrival': True, 'rating': 4.6, 'review_count': 22,
            'image_url': 'https://loremflickr.com/600/600/gamingpc'
        },
        {
            'name': 'BEOS PC Gaming Case',
            'category': cats['gaming'], 'price': 1239.00, 'original_price': 1619.00,
            'is_best_seller': True, 'rating': 4.8, 'review_count': 9,
            'image_url': 'https://loremflickr.com/600/600/computercase'
        },
        {
            'name': 'Gigaby Custome Case, i7/ 16GB / SSD 256GB',
            'category': cats['gaming'], 'price': 1259.00, 'original_price': None,
            'is_hot_offer': True, 'rating': 4.9, 'review_count': 5,
            'image_url': 'https://loremflickr.com/600/600/custompc'
        },
        {
            'name': 'Wireless RGB Gaming Mouse LogicTech',
            'category': cats['gaming'], 'price': 59.00, 'original_price': 89.00,
            'rating': 4.8, 'review_count': 312,
            'image_url': 'https://loremflickr.com/600/600/gamingmouse'
        },
        {
            'name': 'Fantasix Ergonomic Gaming Chair',
            'category': cats['gaming'], 'price': 249.00, 'original_price': 349.00,
            'is_new_arrival': True, 'rating': 4.5, 'review_count': 45,
            'image_url': 'https://loremflickr.com/600/600/gamingchair'
        },

        # --- OFFICE & NETWORKING ---
        {
            'name': 'Home Thearther 4k Laser Projector',
            'category': cats['office'], 'price': 1499.00, 'original_price': 1799.00,
            'rating': 4.9, 'review_count': 34,
            'image_url': 'https://loremflickr.com/600/600/projector'
        },
        {
            'name': 'Canon Wireless Color Laser Printer',
            'category': cats['office'], 'price': 249.00, 'original_price': 299.00,
            'rating': 4.4, 'review_count': 189,
            'image_url': 'https://loremflickr.com/600/600/printer,office'
        },
        {
            'name': 'NetSpeed WiFi 6 Tri-Band Router',
            'category': cats['networking'], 'price': 199.00, 'original_price': 249.00,
            'rating': 4.5, 'review_count': 67,
            'image_url': 'https://loremflickr.com/600/600/router,wifi'
        },

        # --- ACCESSORIES & WATCHES ---
        {
            'name': 'uLosk Mini case 2.0, Xenon i10 / 32GB',
            'category': cats['accessories'], 'price': 1729.00, 'original_price': 2119.00,
            'is_best_seller': True, 'rating': 4.8, 'review_count': 8,
            'image_url': 'https://loremflickr.com/600/600/harddrive'
        },
        {
            'name': 'iSmart 24V Fast Charger Dual Port',
            'category': cats['accessories'], 'price': 9.00, 'original_price': 12.00,
            'is_best_seller': True, 'rating': 4.8, 'review_count': 9,
            'image_url': 'https://loremflickr.com/600/600/charger,plug'
        },
        {
            'name': 'Opplo Watch Series 8 GPS + Cellular Stainless Steel',
            'category': cats['accessories'], 'price': 979.00, 'original_price': 1259.00,
            'is_new_arrival': True, 'rating': 4.5, 'review_count': 0,
            'image_url': 'https://loremflickr.com/600/600/smartwatch'
        }
    ]

    # Keep track of the Deal of the day to add extra images
    deal_of_the_day_product = None

    for p_data in products_data:
        img_url = p_data.pop('image_url')
        is_deal = p_data.get('is_deal_of_day', False)
        
        product = Product.objects.create(**p_data)
        
        # Download main image
        img_file = download_image(img_url, f"{product.slug}.jpg")
        if img_file:
            product.image.save(f"{product.slug}.jpg", img_file, save=True)

        if is_deal:
            deal_of_the_day_product = product

    # Add extra thumbnails for the Deal of the Day
    if deal_of_the_day_product:
        print("📸 Adding extra thumbnails for the Deal of the Day...")
        for i in range(2):
            extra_img_file = download_image(f'https://loremflickr.com/600/800/smartphone?random={i}', f"extra_{i}_{deal_of_the_day_product.slug}.jpg")
            if extra_img_file:
                ProductImage.objects.create(
                    product=deal_of_the_day_product,
                    image=extra_img_file
                )

    print("🎨 Creating Promo Banners...")
    PromoBanner.objects.create(
        section='cellphones_combo',
        title='REDMI NOTE<br>12 PRO+ 5G',
        button_text='SHOP NOW',
        button_link='/shop/?category=cellphones',
        background_gradient='linear-gradient(90deg, #fdfbfb, #ebedee)'
    )
    
    PromoBanner.objects.create(
        section='laptops_combo',
        title='Mobok 2<br>Superchard<br>By M2',
        button_text='Start from $1,199',
        button_link='/shop/?category=laptops',
        background_gradient='#2a2a2a'
    )

    print("✅ Database successfully seeded with 20+ Electronics products!")

if __name__ == '__main__':
    seed_data()