from django.contrib import admin
from .models import *

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name','gender','order']
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name','category','gender','price','stock','is_new_arrival','is_trending','is_deal_of_day']
    list_filter = ['gender','category','is_new_arrival','is_trending','is_deal_of_day']
    search_fields = ['name']
    filter_horizontal = ['sizes','colors']

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_number','first_name','email','total_amount','payment_status','status','created_at']
    list_filter = ['payment_status','status']

admin.site.register(Size)
admin.site.register(Color)
admin.site.register(ProductImage)
admin.site.register(OrderItem)
admin.site.register(Wishlist)
admin.site.register(BlogPost)
admin.site.register(NewsletterSubscriber)
admin.site.register(Coupon)
