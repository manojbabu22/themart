from django import template
from store.models import Wishlist
register = template.Library()

@register.filter
def in_wishlist(product, user):
    if not getattr(user, 'is_authenticated', False):
        return False
    wl = Wishlist.objects.filter(user=user).first()
    return wl.products.filter(pk=product.pk).exists() if wl else False
