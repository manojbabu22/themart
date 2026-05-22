from .models import Cart, Wishlist, Category

def cart_wishlist_context(request):
    cart_count = 0
    wishlist_count = 0

    try:
        if request.user.is_authenticated:
            cart = Cart.objects.filter(user=request.user).first()
            wishlist = Wishlist.objects.filter(user=request.user).first()
            if wishlist:
                wishlist_count = wishlist.products.count()
        else:
            if not request.session.session_key:
                request.session.create()
            cart = Cart.objects.filter(session_key=request.session.session_key).first()

        if cart:
            cart_count = sum(item.quantity for item in cart.items.all())
    except Exception:
        pass

    return {
        'cart_count': cart_count,
        'wishlist_count': wishlist_count,
        'categories_qs': Category.objects.all(),
    }