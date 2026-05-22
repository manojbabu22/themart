import requests
import uuid
import razorpay
import weasyprint
from .models import Wishlist, Product
from django.template.loader import render_to_string
from django.core.mail import send_mail
from django.utils.html import strip_tags
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.conf import settings
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from django.db.models import Count, Q
from .models import *
from .forms import RegisterForm, LoginForm, CheckoutForm


GENDER_LIST = [
    ('', 'All'),
    ('men', 'Men'),
    ('women', 'Women'),
    ('children', 'Children'),
    ('unisex', 'Unisex'),
]


def get_cart(request):
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(
            user=request.user,
            defaults={'session_key': ''}
        )
    else:
        if not request.session.session_key:
            request.session.create()
        cart, _ = Cart.objects.get_or_create(
            session_key=request.session.session_key,
            user=None
        )
    return cart


def home(request):
    context = {
        "categories": Category.objects.all()[:12],
        "new_arrivals": Product.objects.filter(is_new_arrival=True)[:8],
        "trending": Product.objects.filter(is_trending=True)[:8],
        "top_rated": Product.objects.order_by("-rating", "-review_count")[:8],
        "blogs": BlogPost.objects.filter(is_published=True)[:3],
        "deals_of_the_month": Product.objects.filter(is_hot_offer=True).order_by("-created_at")[:3],
        "deals_of_the_day": Product.objects.filter(is_deal_of_day=True).order_by("-created_at"),
        "new_products": Product.objects.order_by("-created_at")[:4],
    }
    return render(request, "store/home.html", context)


def electronics_home(request):
    elec_cat_names = [
        'Laptops', 'PC & Computers', 'Cell Phones', 'Tablets',
        'Gaming & VR', 'Networking', 'Cameras', 'Sounds',
        'Office', 'Storage, USB', 'Accessories'
    ]
    elec_categories = Category.objects.filter(name__in=elec_cat_names)
    elec_products = Product.objects.filter(category__in=elec_categories)

    cellphone_subcats = Category.objects.filter(
        name__in=['iPhone', 'Android', '5G Support', 'Gaming']
    ).annotate(product_count=Count('products'))

    laptop_subcats = Category.objects.filter(
        name__in=['Macbook', 'Gaming PC', 'Laptop Office', 'Laptop 15"', 'M1 2023', 'Secondhand']
    ).annotate(product_count=Count('products'))

    context = {
        "sidebar_categories": elec_categories,
        "top_categories": elec_categories[:4],
        "featured_brands": elec_categories[:4],
        "deals_of_the_day": elec_products.filter(is_deal_of_day=True).order_by("-created_at"),
        "best_sellers": elec_products.filter(is_best_seller=True).order_by("-rating")[:8],
        "new_arrivals": elec_products.filter(is_new_arrival=True).order_by("-created_at")[:4],
        "cellphone_banner": PromoBanner.objects.filter(section='cellphones_combo').first(),
        "laptop_banner": PromoBanner.objects.filter(section='laptops_combo').first(),
        "cellphones": elec_products.filter(category__name='Cell Phones')[:8],
        "laptops": elec_products.filter(category__name='Laptops')[:8],
        "cellphone_subcats": cellphone_subcats,
        "laptop_subcats": laptop_subcats,
    }
    return render(request, "store/electronics.html", context)


def shop(request):
    products = Product.objects.select_related('category').all()

    selected_category = request.GET.get('category', '').strip()
    selected_gender = request.GET.get('gender', '').strip()
    search_query = request.GET.get('q', '').strip()
    min_price = request.GET.get('min_price', '').strip()
    max_price = request.GET.get('max_price', '').strip()
    sort = request.GET.get('sort', '').strip()

    if selected_category:
        products = products.filter(category__slug=selected_category)

    if selected_gender:
        products = products.filter(gender=selected_gender)

    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(category__name__icontains=search_query)
        )

    if min_price:
        try:
            products = products.filter(price__gte=float(min_price))
        except ValueError:
            pass

    if max_price:
        try:
            products = products.filter(price__lte=float(max_price))
        except ValueError:
            pass

    if sort == 'price_asc':
        products = products.order_by('price')
    elif sort == 'price_desc':
        products = products.order_by('-price')
    elif sort == 'newest':
        products = products.order_by('-created_at')
    elif sort == 'rating':
        products = products.order_by('-rating')
    elif sort == 'name_asc':
        products = products.order_by('name')
    elif sort == 'name_desc':
        products = products.order_by('-name')
    else:
        products = products.order_by('-created_at')

    paginator = Paginator(products, 12)
    page_obj = paginator.get_page(request.GET.get('page', 1))

    return render(request, 'store/shop.html', {
        'products': page_obj,
        'page_obj': page_obj,
        'categories': Category.objects.all().order_by('name'),
        'selected_category': selected_category,
        'selected_gender': selected_gender,
        'search_query': search_query,
        'min_price': min_price,
        'max_price': max_price,
        'sort': sort,
        'gender_choices': GENDER_LIST,
    })


def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.prefetch_related('sizes', 'colors', 'extra_images'),
        slug=slug
    )

    related = Product.objects.filter(category=product.category).exclude(pk=product.pk)[:8]

    return render(request, 'store/product_detail.html', {
        'product': product,
        'related': related,
        'sizes': product.sizes.all(),
        'colors': product.colors.all(),
        'gallery_images': product.extra_images.all(),
    })


def quick_view(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'store/includes/quick_view.html', {'product': product})


def categories(request):
    return render(request, 'store/categories.html', {'categories': Category.objects.all()})


def gender_page(request, gender):
    paginator = Paginator(Product.objects.filter(gender=gender), 12)
    return render(request, 'store/gender_page.html', {
        'products': paginator.get_page(request.GET.get('page', 1)),
        'page_title': gender.title(),
        'gender': gender,
    })


def jewellery(request):
    paginator = Paginator(Product.objects.filter(category__name__icontains='jewel'), 12)
    return render(request, 'store/gender_page.html', {
        'products': paginator.get_page(request.GET.get('page', 1)),
        'page_title': 'Jewellery',
    })


def perfume(request):
    paginator = Paginator(Product.objects.filter(category__name__icontains='perfume'), 12)
    return render(request, 'store/gender_page.html', {
        'products': paginator.get_page(request.GET.get('page', 1)),
        'page_title': 'Perfume',
    })


def hot_offers(request):
    paginator = Paginator(Product.objects.filter(is_hot_offer=True), 12)
    return render(request, 'store/gender_page.html', {
        'products': paginator.get_page(request.GET.get('page', 1)),
        'page_title': 'Hot Offers',
    })


def search(request):
    q = request.GET.get('q', '')
    products = Product.objects.filter(name__icontains=q) if q else Product.objects.none()
    return render(request, 'store/search.html', {'products': products, 'query': q})


def cart_view(request):
    cart = get_cart(request)
    items = cart.items.select_related('product', 'size', 'color').all()
    total = sum(i.subtotal for i in items)

    if total == 0:
        discount_amount = 0
        shipping = 0
        grand_total = 0
    else:
        discount_amount = request.session.get('discount_amount', 0)
        final_total = total - discount_amount
        if final_total < 0:
            final_total = 0
        shipping = request.session.get('shipping_charge', 0)
        grand_total = final_total + shipping

    return render(request, 'store/cart.html', {
        'items': items,
        'total': total,
        'discount_amount': discount_amount,
        'shipping': shipping,
        'final_total': grand_total,
    })


def update_shipping(request):
    if request.method == 'POST':
        country = request.POST.get('country')

        if country == 'India':
            shipping_charge = 49
        else:
            shipping_charge = 500

        request.session['shipping_country'] = country
        request.session['shipping_charge'] = shipping_charge
        messages.success(request, f"Shipping updated for {country}.")

    return redirect('store:cart')


def apply_coupon(request):
    if request.method == 'POST':
        code = request.POST.get('coupon_code', '').strip().lower()

        if code == 'a1234321':
            request.session['coupon_code'] = 'a1234321'
            request.session['discount_amount'] = 10
            messages.success(request, "Coupon applied successfully!")
        else:
            request.session.pop('coupon_code', None)
            request.session.pop('discount_amount', None)

            if code:
                messages.error(request, "Invalid coupon code.")
            else:
                messages.info(request, "Coupon removed.")

    return redirect('store:cart')


@require_POST
def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk)
    cart = get_cart(request)
    qty = int(request.POST.get('quantity', 1))
    size = Size.objects.filter(pk=request.POST.get('size_id')).first() if request.POST.get('size_id') else None
    color = Color.objects.filter(pk=request.POST.get('color_id')).first() if request.POST.get('color_id') else None

    item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        size=size,
        color=color
    )
    item.quantity = item.quantity + qty if not created else qty
    item.save()

    messages.success(request, f'{product.name} added to cart.')
    return redirect(request.META.get('HTTP_REFERER', '/'))


@require_POST
def update_cart(request, item_id):
    item = get_object_or_404(CartItem, pk=item_id)
    qty = int(request.POST.get('quantity', 1))

    if qty <= 0:
        item.delete()
    else:
        item.quantity = qty
        item.save()

    return redirect('store:cart')


@require_POST
def remove_from_cart(request, item_id):
    CartItem.objects.filter(pk=item_id).delete()
    return redirect('store:cart')


# 1. The view to SHOW the wishlist page
def wishlist_view(request):
    # This handles the GET request to /wishlist/
    # No product_id needed here!
    wishlist, created = Wishlist.objects.get_or_create(user=request.user)
    return render(request, 'store/wishlist.html', {'wishlist': wishlist})

# 2. The view to ADD a product to the wishlist
def add_to_wishlist(request, product_id):
    if request.method == 'POST' and request.user.is_authenticated:
        product = get_object_or_404(Product, pk=product_id)
        wishlist, created = Wishlist.objects.get_or_create(user=request.user)
        
        if product in wishlist.products.all():
            wishlist.products.remove(product)
            return JsonResponse({'success': True, 'action': 'removed'})
        else:
            wishlist.products.add(product)
            return JsonResponse({'success': True, 'action': 'added'})
            
    return JsonResponse({'success': False}, status=403)

def remove_from_wishlist(request, product_id):
    wishlist = get_object_or_404(Wishlist, user=request.user)
    product = get_object_or_404(Product, pk=product_id)
    
    wishlist.products.remove(product)
    return redirect('store:wishlist')


@login_required
@require_POST
def toggle_wishlist(request, pk):
    product = get_object_or_404(Product, pk=pk)
    wl, _ = Wishlist.objects.get_or_create(user=request.user)

    if wl.products.filter(pk=pk).exists():
        wl.products.remove(product)
        status = 'removed'
    else:
        wl.products.add(product)
        status = 'added'

    return JsonResponse({'status': status, 'count': wl.products.count()})


def checkout(request):
    cart = get_cart(request)
    items = cart.items.select_related('product', 'size', 'color').all()

    if not items:
        messages.error(request, 'Your cart is empty.')
        return redirect('store:cart')

    subtotal = sum(i.subtotal for i in items)
    shipping_charge = request.session.get('shipping_charge', 0 if subtotal >= 999 else 49)
    discount = request.session.get('discount_amount', 0)
    session_coupon = request.session.get('coupon_code', '')
    coupon_msg = ''

    if request.method == 'POST':
        form = CheckoutForm(request.POST)

        if form.is_valid():
            cd = form.cleaned_data
            coupon_code = cd.get('coupon_code', '').strip().lower()

            if coupon_code:
                if coupon_code == 'a1234321':
                    discount = 10
                else:
                    try:
                        coupon = Coupon.objects.get(code__iexact=coupon_code, is_active=True)
                        if subtotal >= coupon.min_order:
                            if coupon.discount_type == 'percent':
                                discount = float(subtotal) * float(coupon.discount_value) / 100
                            else:
                                discount = float(coupon.discount_value)
                        else:
                            coupon_msg = f'Minimum order ${coupon.min_order} required.'
                            discount = 0
                    except Coupon.DoesNotExist:
                        coupon_msg = 'Invalid coupon.'
                        discount = 0
            else:
                discount = 0

            grand_total = float(subtotal) - float(discount) + float(shipping_charge)
            if grand_total < 0:
                grand_total = 0

            if not coupon_msg:
                order = Order.objects.create(
                    user=request.user if request.user.is_authenticated else None,
                    first_name=cd['first_name'],
                    last_name=cd['last_name'],
                    email=cd['email'],
                    phone=cd['phone'],
                    address=cd['address'],
                    city=cd['city'],
                    state=cd['state'],
                    pincode=cd['pincode'],
                    country=cd['country'],
                    total_amount=subtotal,
                    discount_amount=discount,
                    shipping_charge=shipping_charge,
                    coupon_code=coupon_code,
                    notes=cd.get('notes', ''),
                    payment_method='razorpay'
                )

                for item in items:
                    OrderItem.objects.create(
                        order=order,
                        product=item.product,
                        name=item.product.name,
                        price=item.product.price,
                        quantity=item.quantity,
                        size=item.size.name if item.size else '',
                        color=item.color.name if item.color else ''
                    )

                try:
                    client = razorpay.Client(auth=(
                        settings.RAZORPAY_KEY_ID,
                        settings.RAZORPAY_KEY_SECRET
                    ))

                    razorpay_order = client.order.create({
                        "amount": int(round(grand_total * 100)),
                        "currency": "INR",
                        "receipt": order.order_number,
                        "payment_capture": 1
                    })

                    order.razorpay_order_id = razorpay_order["id"]
                    order.save()

                    callback_url = request.build_absolute_uri(
                        f"/payment/verify/?order_id={order.pk}"
                    )

                    return render(request, "store/payment.html", {
                        "order": order,
                        "razorpay_key_id": settings.RAZORPAY_KEY_ID,
                        "razorpay_order_id": razorpay_order["id"],
                        "amount_paise": int(round(grand_total * 100)),
                        "callback_url": callback_url,
                    })

                except Exception as e:
                    order.payment_status = "failed"
                    order.save()
                    messages.error(request, f"Razorpay error: {e}")
                    return redirect("store:checkout")
    else:
        initial = {}
        if request.user.is_authenticated:
            initial = {
                'first_name': request.user.first_name,
                'last_name': request.user.last_name,
                'email': request.user.email,
            }

        if session_coupon:
            initial['coupon_code'] = session_coupon

        form = CheckoutForm(initial=initial)

    grand_total = subtotal - discount + shipping_charge
    if grand_total < 0:
        grand_total = 0

    return render(request, 'store/checkout.html', {
        'form': form,
        'items': items,
        'subtotal': subtotal,
        'shipping_charge': shipping_charge,
        'discount': discount,
        'grand_total': grand_total,
        'coupon_msg': coupon_msg,
    })


@csrf_exempt
def payment_verify(request):
    if request.method != "POST":
        messages.error(request, "Invalid payment callback.")
        return redirect("store:cart")

    order_pk = request.GET.get("order_id")
    order = get_object_or_404(Order, pk=order_pk)

    razorpay_payment_id = request.POST.get("razorpay_payment_id")
    razorpay_order_id = request.POST.get("razorpay_order_id")
    razorpay_signature = request.POST.get("razorpay_signature")

    client = razorpay.Client(auth=(
        settings.RAZORPAY_KEY_ID,
        settings.RAZORPAY_KEY_SECRET
    ))

    try:
        client.utility.verify_payment_signature({
            "razorpay_payment_id": razorpay_payment_id,
            "razorpay_order_id": razorpay_order_id,
            "razorpay_signature": razorpay_signature
        })

        order.razorpay_payment_id = razorpay_payment_id
        order.razorpay_order_id = razorpay_order_id
        order.razorpay_signature = razorpay_signature
        order.payment_status = "paid"
        order.status = "processing"
        order.save()

        cart = get_cart(request)
        cart.items.all().delete()

        return redirect("store:payment_success", pk=order.pk)

    except Exception:
        order.payment_status = "failed"
        order.save()
        return redirect("store:payment_failed", pk=order.pk)


def payment_success(request, pk):
    order = get_object_or_404(Order, pk=pk)
    return render(request, 'store/payment_success.html', {'order': order})


def payment_failed(request, pk):
    order = get_object_or_404(Order, pk=pk)
    return render(request, 'store/payment_failed.html', {'order': order})


def blog(request):
    paginator = Paginator(BlogPost.objects.filter(is_published=True), 9)
    return render(request, 'store/blog.html', {
        'posts': paginator.get_page(request.GET.get('page', 1))
    })


def blog_detail(request, slug):
    post = get_object_or_404(BlogPost, slug=slug, is_published=True)
    related = BlogPost.objects.filter(is_published=True).exclude(pk=post.pk)[:3]
    return render(request, 'store/blog_detail.html', {
        'post': post,
        'related': related,
    })


def register_view(request):
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save(commit=False)
        user.set_password(form.cleaned_data['password'])
        user.save()
        
        # --- SEND WELCOME EMAIL ---
        try:
            subject = 'Welcome to TheMart! Account Confirmed.'
            # We will create this beautiful HTML template in the next step
            html_message = render_to_string('store/emails/welcome_email.html', {'user': user})
            plain_message = strip_tags(html_message) # Fallback for older email clients
            from_email = settings.DEFAULT_FROM_EMAIL
            to_email = user.email
            
            send_mail(
                subject, 
                plain_message, 
                from_email, 
                [to_email], 
                html_message=html_message,
                fail_silently=True # Prevents your site from crashing if the email server glitches
            )
        except Exception as e:
            print(f"Email failed to send: {e}")
        # --------------------------

        login(request, user)
        messages.success(request, f"Welcome {user.first_name}! A confirmation email has been sent to {user.email}.")
        return redirect('store:home')
        
    return render(request, 'store/register.html', {'form': form})

def login_view(request):
    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        return redirect('store:home')
    return render(request, 'store/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('store:home')


def newsletter_subscribe(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        if email:
            NewsletterSubscriber.objects.get_or_create(email=email)

        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'status': 'ok'})

        messages.success(request, 'Subscribed successfully.')

    return redirect(request.META.get('HTTP_REFERER', '/'))


@login_required
def my_orders(request):
    # Fetch orders for the logged-in user, newest first
    orders = Order.objects.filter(user=request.user).order_by('-id')
    return render(request, 'store/my_orders.html', {'orders': orders})


@login_required
def order_detail(request, order_id):
    # Securely get the order, ensuring it belongs to the logged-in user
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    # Fetch all items that belong to this specific order
    items = OrderItem.objects.filter(order=order)
    
    return render(request, 'store/order_detail.html', {
        'order': order,
        'items': items
    })


@login_required
def download_invoice(request, order_id):
    # Fetch order securely
    order = get_object_or_404(Order, id=order_id, user=request.user)
    items = OrderItem.objects.filter(order=order)
    
    # Render the HTML template with the order data
    html_string = render_to_string('store/invoice_pdf.html', {
        'order': order,
        'items': items
    })
    
    # Create the HTTP response as a PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Invoice_{order.order_number}.pdf"'
    
    # Convert HTML to PDF using WeasyPrint
    weasyprint.HTML(string=html_string).write_pdf(response)
    
    return response