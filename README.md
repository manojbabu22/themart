# TheMart Django Project

## Setup
```bash
pip install django pillow requests
cd themart_project
python manage.py makemigrations store
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Cashfree TEST
- Card: 4111 1111 1111 1111
- CVV: 123
- Expiry: any future date
- UPI: success@cashfree

## Pages
- Home, Shop, Product Detail
- Categories, Men, Women, Jewellery, Perfume, Hot Offers
- Cart, Checkout, Cashfree Payment, Success/Failed
- Wishlist, Register, Login
- Blog, Blog Detail, Search
