from django.urls import path
from . import views

app_name = 'store'

urlpatterns = [
    
    # Main Pages
    path('', views.home, name='home'),
    path('electronics/', views.electronics_home, name='electronics_home'),

    # Shop & Products
    path('shop/', views.shop, name='shop'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    path('quick-view/<int:pk>/', views.quick_view, name='quick_view'),

    # Categories & Filters
    path('categories/', views.categories, name='categories'),
    path('mens/', views.gender_page, {'gender': 'men'}, name='mens'),
    path('womens/', views.gender_page, {'gender': 'women'}, name='womens'),
    path('jewellery/', views.jewellery, name='jewellery'),
    path('perfume/', views.perfume, name='perfume'),
    path('hot-offers/', views.hot_offers, name='hot_offers'),
    path('search/', views.search, name='search'),

    # Cart Management
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:pk>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:item_id>/', views.update_cart, name='update_cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('apply-coupon/', views.apply_coupon, name='apply_coupon'),
    path('update-shipping/', views.update_shipping, name='update_shipping'),

    # Wishlist
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('add-to-wishlist/<int:product_id>/', views.add_to_wishlist, name='add_to_wishlist'),
    path('wishlist/remove/<int:product_id>/', views.remove_from_wishlist, name='remove_from_wishlist'),
    path('wishlist/toggle/<int:pk>/', views.toggle_wishlist, name='toggle_wishlist'),

    # Checkout & Payment
    path('checkout/', views.checkout, name='checkout'),
    path('payment/verify/', views.payment_verify, name='payment_verify'),
    path('payment/success/<int:pk>/', views.payment_success, name='payment_success'),
    path('payment/failed/<int:pk>/', views.payment_failed, name='payment_failed'),

    # Blog
    path('blog/', views.blog, name='blog'),
    path('blog/<slug:slug>/', views.blog_detail, name='blog_detail'),

    # Authentication & Users
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),


    path('my-orders/', views.my_orders, name='my_orders'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
    path('order/<int:order_id>/invoice/', views.download_invoice, name='download_invoice'),

    # Newsletter
    path('newsletter/subscribe/', views.newsletter_subscribe, name='newsletter_subscribe'),
]