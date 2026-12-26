
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import JsonResponse, HttpResponseForbidden
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import (
    Product,
    Wishlist,
    Order,
    OrderItem,
    ProductReview,
    CustomRequest,
    ProductCareGuide,
    Product360Image,
    DigitalWarranty,
    ReturnReplacement,
    OrderNotification,
    SupportChat,
    ChatMessage,
    SparePartRequest,
)

from .forms import RegisterForm, LoginForm

from PIL import Image, UnidentifiedImageError
import imagehash




# HOME
def home(request):
    return render(request, 'home/home.html')
# ABOUT
def about(request):
    return render(request, 'home/about.html')


# PRODUCT - SEARCH + CATEGORY FILTER
def product(request):
    products = Product.objects.all()

    search = request.GET.get('search', '').strip()
    category = request.GET.get('category', '').strip()

    if search:
        products = products.filter(name__icontains=search)

    if category:
        products = products.filter(category__iexact=category)

    categories = Product.objects.values_list(
        'category', flat=True
    ).distinct()

    return render(request, 'home/product.html', {
        'products': products,
        'search': search,
        'category': category,
        'categories': categories
    })


# PRODUCT DETAILS

def product_details(request, id):

    selected_product = get_object_or_404(Product, id=id)

    reviews = ProductReview.objects.filter(
        product=selected_product
    ).select_related('user').order_by('-created_at')

    care_guide = ProductCareGuide.objects.filter(
        product=selected_product
    ).first()

    product_360_images = Product360Image.objects.filter(
        product=selected_product
    ).order_by('order', 'id')

    return render(request, 'home/product_details.html', {
        'product': selected_product,
        'reviews': reviews,
        'care_guide': care_guide,
        'product_360_images': product_360_images
    })


# GALLERY
def gallery(request):
    products = Product.objects.all()

    return render(request, 'home/gallery.html', {
        'products': products
    })


# ADD TO CART
def add_to_cart(request, id):
    selected_product = get_object_or_404(Product, id=id)

    cart_data = request.session.get('cart', {})
    product_id = str(id)

    quantity = int(cart_data.get(product_id, 0))

    if quantity < selected_product.stock:
        cart_data[product_id] = quantity + 1
        request.session['cart'] = cart_data
        request.session.modified = True

        messages.success(request, 'Product added to cart!')
    else:
        messages.warning(request, 'Available stock limit reached.')

    return redirect('cart')


# CART
def cart(request):
    cart_data = request.session.get('cart', {})
    cart_items = []
    total = 0

    for product_id, quantity in cart_data.items():
        selected_product = Product.objects.filter(
            id=product_id
        ).first()

        if selected_product:
            quantity = int(quantity)
            subtotal = selected_product.price * quantity

            cart_items.append({
                'product': selected_product,
                'quantity': quantity,
                'subtotal': subtotal
            })

            total += subtotal

    return render(request, 'home/cart.html', {
        'cart_items': cart_items,
        'total': total
    })


# UPDATE CART QUANTITY
def update_cart(request, id):
    if request.method == 'POST':
        cart_data = request.session.get('cart', {})
        selected_product = get_object_or_404(Product, id=id)

        try:
            quantity = int(request.POST.get('quantity', 1))
        except (ValueError, TypeError):
            messages.error(request, 'Enter a valid quantity.')
            return redirect('cart')

        if quantity <= 0:
            cart_data.pop(str(id), None)

        elif quantity <= selected_product.stock:
            cart_data[str(id)] = quantity

        else:
            messages.warning(request, 'Available stock limit reached.')

        request.session['cart'] = cart_data
        request.session.modified = True

    return redirect('cart')


# REMOVE FROM CART
def remove_from_cart(request, id):
    cart_data = request.session.get('cart', {})
    cart_data.pop(str(id), None)

    request.session['cart'] = cart_data
    request.session.modified = True

    return redirect('cart')



# REGISTER
def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Registration successful! Please login to continue.'
            )

            return redirect('login')

    else:
        form = RegisterForm()

    return render(request, 'home/register.html', {
        'form': form
    })



# LOGIN
def user_login(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)

        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']

            user = authenticate(
                request,
                username=username,
                password=password
            )

            if user is not None:
                login(request, user)
                return redirect('home')
            else:
                form.add_error(None, 'Invalid username or password.')
    else:
        form = LoginForm()

    return render(request, 'home/login.html', {
        'form': form
    })


# LOGOUT
def user_logout(request):
    logout(request)
    return redirect('home')


# ADD TO WISHLIST
@login_required
def add_wishlist(request, id):
    selected_product = get_object_or_404(Product, id=id)

    Wishlist.objects.get_or_create(
        user=request.user,
        product=selected_product
    )

    messages.success(request, 'Added to wishlist!')

    return redirect('wishlist')


# WISHLIST PAGE
@login_required
def wishlist(request):
    wishlist_items = Wishlist.objects.filter(
        user=request.user
    ).select_related('product')

    return render(request, 'home/wishlist.html', {
        'wishlist_items': wishlist_items
    })


# REMOVE FROM WISHLIST
@login_required
def remove_wishlist(request, id):
    Wishlist.objects.filter(
        user=request.user,
        product_id=id
    ).delete()

    return redirect('wishlist')
# CHECKOUT PAGE
@login_required
def checkout(request):

    cart_data = request.session.get('cart', {})

    if not cart_data:
        messages.warning(request, 'Your cart is empty.')
        return redirect('cart')

    return render(request, 'home/checkout.html')



# PLACE ORDER
@login_required
def place_order(request):

    if request.method != 'POST':
        return redirect('checkout')

    cart_data = request.session.get('cart', {})

    if not cart_data:
        messages.warning(request, 'Your cart is empty.')
        return redirect('cart')

    customer_name = request.POST.get('customer_name', '').strip()
    phone = request.POST.get('phone', '').strip()
    address = request.POST.get('address', '').strip()
    city = request.POST.get('city', '').strip()
    pincode = request.POST.get('pincode', '').strip()
    payment_method = request.POST.get('payment_method', '').strip()

    if not all([
        customer_name, phone, address,
        city, pincode, payment_method
    ]):
        messages.error(request, 'Please fill all the details.')
        return redirect('checkout')

    if payment_method not in ['Cash on Delivery', 'COD']:
        messages.error(request, 'Please select a valid payment method.')
        return redirect('checkout')

    try:
        with transaction.atomic():

            total_amount = 0
            order_products = []

            for product_id, quantity in cart_data.items():

                selected_product = Product.objects.select_for_update().get(
                    id=product_id
                )

                quantity = int(quantity)

                if quantity <= 0 or quantity > selected_product.stock:
                    raise ValueError(
                        f'Insufficient stock for {selected_product.name}'
                    )

                subtotal = selected_product.price * quantity
                total_amount += subtotal

                order_products.append((selected_product, quantity))

            order = Order.objects.create(
                user=request.user,
                customer_name=customer_name,
                phone=phone,
                address=address,
                city=city,
                pincode=pincode,
                payment_method='Cash on Delivery',
                total_amount=total_amount
            )

            custom_id = request.session.get('custom_request_id')

            if custom_id:
                CustomRequest.objects.filter(
                    id=custom_id,
                    user=request.user,
                    order__isnull=True
                ).update(order=order)

            for selected_product, quantity in order_products:

                order_item = OrderItem.objects.create(
                    order=order,
                    product=selected_product,
                    quantity=quantity,
                    price=selected_product.price
                )

                # AUTOMATIC DIGITAL WARRANTY
                DigitalWarranty.objects.get_or_create(
                    order_item=order_item,
                    defaults={
                        'purchase_date': order.order_date.date(),
                        'warranty_months': 12
                    }
                )

                selected_product.stock -= quantity
                selected_product.save(update_fields=['stock'])

        request.session['cart'] = {}
        request.session.pop('custom_request_id', None)
        request.session.modified = True

        messages.success(request, 'Order placed successfully!')

        return render(request, 'home/order_success.html', {
            'order': order
        })

    except (Product.DoesNotExist, ValueError) as error:
        messages.error(request, str(error))
        return redirect('cart')

# MY ORDERS
@login_required
def my_orders(request):
    orders = Order.objects.filter(
        user=request.user
    ).prefetch_related(
        'items__product'
    ).order_by('-order_date')

    return render(request, 'home/my_orders.html', {
        'orders': orders
    })


# ORDER DETAILS
@login_required
def order_details(request, id):
    order = get_object_or_404(
        Order.objects.prefetch_related('items__product'),
        id=id,
        user=request.user
    )

    return render(request, 'home/order_details.html', {
        'order': order
    })


# ORDER TRACKING
@login_required
def order_tracking(request, id):
    order = get_object_or_404(
        Order,
        id=id,
        user=request.user
    )

    return render(request, 'home/order_tracking.html', {
        'order': order
    })


# ADD PRODUCT REVIEW
@login_required
def add_review(request, id):
    product = get_object_or_404(Product, id=id)

    if request.method == 'POST':
        rating = request.POST.get('rating')
        comment = request.POST.get('comment', '').strip()

        if not rating or not comment:
            messages.error(request, 'Please enter rating and review.')

        elif not rating.isdigit() or int(rating) not in range(1, 6):
            messages.error(request, 'Please select a valid rating.')

        else:
            ProductReview.objects.create(
                user=request.user,
                product=product,
                rating=int(rating),
                comment=comment
            )

            messages.success(
                request,
                'Your review was added successfully!'
            )

    return redirect('product_details', id=id)


# CUSTOM PRODUCT REQUEST
@login_required
def custom_request(request, id):
    product = get_object_or_404(Product, id=id)

    if request.method == 'POST':
        required_size = request.POST.get('required_size', '').strip()
        design_details = request.POST.get('design_details', '').strip()
        quantity = request.POST.get('quantity', '1')
        reference_image = request.FILES.get('reference_image')

        if not required_size or not design_details:
            messages.error(request, 'Please fill all required details.')

        elif not quantity.isdigit() or int(quantity) < 1:
            messages.error(request, 'Enter a valid quantity.')

        else:
            custom = CustomRequest.objects.create(
                user=request.user,
                product=product,
                required_size=required_size,
                design_details=design_details,
                reference_image=reference_image,
                quantity=int(quantity)
            )

            request.session['custom_request_id'] = custom.id

            messages.success(
                request,
                'Your customization request was submitted!'
            )

            return redirect('product_details', id=id)

    return render(request, 'home/custom_request.html', {
        'product': product
    })

# RETURN & REPLACEMENT REQUEST
@login_required
def return_replacement(request, item_id):

    order_item = get_object_or_404(
        OrderItem.objects.select_related('order', 'product'),
        id=item_id,
        order__user=request.user
    )

    if request.method == 'POST':

        request_type = request.POST.get('request_type')
        reason = request.POST.get('reason', '').strip()

        if order_item.order.status != 'Delivered':
            messages.error(
                request,
                'Return or replacement is available only for delivered orders.'
            )

        elif request_type not in ['Return', 'Replacement'] or not reason:
            messages.error(
                request,
                'Please select a request type and enter the reason.'
            )

        elif ReturnReplacement.objects.filter(
            order=order_item.order,
            product=order_item.product,
            status__in=['Pending', 'Approved']
        ).exists():
            messages.warning(
                request,
                'A request already exists for this product.'
            )

        else:
            ReturnReplacement.objects.create(
                order=order_item.order,
                user=request.user,
                product=order_item.product,
                request_type=request_type,
                reason=reason
            )

            messages.success(
                request,
                'Your return/replacement request submitted successfully!'
            )

            return redirect('my_orders')

    return render(request, 'home/return_replacement.html', {
        'order_item': order_item
    })
    
# CANCEL ORDER
@login_required
def cancel_order(request, id):
    order = get_object_or_404(
        Order,
        id=id,
        user=request.user
    )

    if request.method == 'POST':
        if order.status in ['Pending', 'Confirmed']:
            order.status = 'Cancelled'
            order.save(update_fields=['status'])

            messages.success(
                request,
                'Your order has been cancelled.'
            )
        else:
            messages.warning(
                request,
                'This order cannot be cancelled now.'
            )

    return redirect('my_orders')

@login_required
def spare_parts_request(request, id):

    product = get_object_or_404(Product, id=id)

    if request.method == "POST":

        part_name = request.POST.get('part_name')
        description = request.POST.get('description')
        quantity = request.POST.get('quantity')

        if part_name and description and quantity:

            SparePartRequest.objects.create(
                user=request.user,
                product=product,
                part_name=part_name,
                description=description,
                quantity=int(quantity)
            )

            messages.success(
                request,
                "Your spare parts request submitted successfully!"
            )

            return redirect('product_details', id=product.id)

        messages.error(request, "Please fill all the fields.")

    return render(request, 'home/spare_parts_request.html', {
        'product': product
    })
# AUTOMATIC WARRANTY GENERATION

def generate_order_warranties(order):

    if order.status == 'Delivered':

        for item in order.items.all():

            DigitalWarranty.objects.get_or_create(
                order_item=item,
                defaults={
                    'warranty_months': 12,
                }
            )
@login_required
def my_warranties(request):

    warranties = DigitalWarranty.objects.filter(
        order_item__order__user=request.user
    ).select_related(
        'order_item__product',
        'order_item__order'
    ).order_by('-created_at')

    return render(
        request,
        'home/my_warranties.html',
        {'warranties': warranties}
    )
@login_required
def order_notifications_api(request):
    notifications = OrderNotification.objects.filter(
        user=request.user
    ).order_by('-created_at')[:30]

    data = []

    for item in notifications:
        data.append({
            'id': item.id,
            'title': item.title,
            'message': item.message,
            'is_read': item.is_read,
            'created_at': timezone.localtime(
                item.created_at
            ).strftime('%d %b %Y %I:%M %p')
        })

    unread_count = OrderNotification.objects.filter(
        user=request.user,
        is_read=False
    ).count()

    return JsonResponse({
        'notifications': data,
        'unread_count': unread_count
    })


@login_required
@require_POST
def mark_order_notifications_read(request):
    OrderNotification.objects.filter(
        user=request.user,
        is_read=False
    ).update(is_read=True)

    return JsonResponse({'success': True})
# AI IMAGE-BASED PRODUCT SEARCH
def image_search(request):

    matched_products = []
    uploaded_filename = None
    error = None

    if request.method == 'POST':

        uploaded_image = request.FILES.get('product_image')

        if not uploaded_image:
            error = "Please select an image."

        elif uploaded_image.size > 5 * 1024 * 1024:
            error = "Image size must be below 5 MB."

        elif not uploaded_image.content_type.startswith('image/'):
            error = "Please upload a valid image."

        else:
            try:
                uploaded_image.seek(0)

                with Image.open(uploaded_image) as img:
                    img.verify()

                uploaded_image.seek(0)

                with Image.open(uploaded_image) as img:
                    uploaded_hash = imagehash.phash(
                        img.convert('RGB')
                    )

                uploaded_filename = uploaded_image.name

                products = Product.objects.exclude(image='')

                for product in products:

                    try:
                        with product.image.open('rb') as image_file:
                            with Image.open(image_file) as img:

                                product_hash = imagehash.phash(
                                    img.convert('RGB')
                                )

                        difference = uploaded_hash - product_hash

                        similarity = round(
                            (1 - difference / 64) * 100,
                            2
                        )

                        if similarity >= 45:
                            matched_products.append({
                                'product': product,
                                'similarity': similarity
                            })

                    except (OSError, ValueError):
                        continue

                matched_products.sort(
                    key=lambda x: x['similarity'],
                    reverse=True
                )

            except (UnidentifiedImageError, OSError, ValueError):
                error = "Unable to read this image. Please try another image."

    return render(request, 'home/image_search.html', {
        'matched_products': matched_products,
        'uploaded_filename': uploaded_filename,
        'error': error
    })

# CUSTOMER SUPPORT CHAT

@login_required
def support_chat(request):

    if request.user.is_staff:
        chats = SupportChat.objects.all().order_by('-created_at')
    else:
        chats = SupportChat.objects.filter(
            customer=request.user
        ).order_by('-created_at')

    if request.method == "POST":
        subject = request.POST.get('subject', '').strip()

        if subject:
            chat = SupportChat.objects.create(
                customer=request.user,
                subject=subject
            )
            return redirect(f'/support-chat/?chat_id={chat.id}')

    chat_id = request.GET.get('chat_id')
    selected_chat = None
    chat_messages = []

    if chat_id:
        selected_chat = get_object_or_404(SupportChat, id=chat_id)

        if not request.user.is_staff and selected_chat.customer != request.user:
            return HttpResponseForbidden("Access denied")

        chat_messages = selected_chat.messages.all().order_by('sent_at')

    return render(request, 'home/support_chat.html', {
        'chats': chats,
        'selected_chat': selected_chat,
        'chat_messages': chat_messages,
    })


@login_required
def send_message(request, chat_id):

    if request.method != "POST":
        return redirect('support_chat')

    chat = get_object_or_404(SupportChat, id=chat_id)

    if not request.user.is_staff and chat.customer != request.user:
        return HttpResponseForbidden("Access denied")

    if chat.status == 'Closed':
        return redirect(f'/support-chat/?chat_id={chat.id}')

    message = request.POST.get('message', '').strip()

    if message:
        ChatMessage.objects.create(
            chat=chat,
            sender=request.user,
            message=message
        )

        if request.user.is_staff:
            chat.status = 'Replied'
        else:
            chat.status = 'Open'

        chat.save()

    return redirect(f'/support-chat/?chat_id={chat.id}')
# CUSTOMER SETTINGS

@login_required
def settings_page(request):

    return render(request, 'home/settings.html')