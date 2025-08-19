from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.contrib.auth import login as auth_login, logout as auth_logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator, EmptyPage
from django.core import management
from django.core.files.storage import FileSystemStorage
from django.contrib.auth.models import User
from django.conf import settings
from .forms import ProductForm, UserCreateForm, UserRegisterForm, UserUpdateForm, ProfileUpdateForm
import uuid
import os
import logging
from datetime import datetime
from .models import Product, Category, Sub_Category, Brand, Cart, Wishlist, Comparison, Order, contact_us,UserProfile
from .tasks import send_order_confirmation

logger = logging.getLogger(__name__)

def master(request):
    return render(request, 'base.html')

def Index(request):
    category = Category.objects.all()
    brand = Brand.objects.all()
    categoryID = request.GET.get('category')
    brandID = request.GET.get('brand')

    products = Product.objects.all()[:12]  # Amazon-like: Featured products
    if categoryID:
        products = Product.objects.filter(sub_category=categoryID).order_by('-id')
    elif brandID:
        products = Product.objects.filter(brand=brandID).order_by('-id')

    viewed_product_ids = request.session.get('viewed_products', [])
    viewed_products = Product.objects.filter(id__in=viewed_product_ids)

    context = {
        'category': category,
        'product': products,
        'brand': brand,
        'viewed_products': viewed_products,
    }
    return render(request, 'index.html', context)

def Product_Detail(request, id):
    product = get_object_or_404(Product, id=id)
    viewed_products = request.session.get('viewed_products', [])
    if id not in viewed_products:
        viewed_products.append(id)
        request.session['viewed_products'] = viewed_products[:5]
        product.view_count += 1
        product.save()
    related_products = Product.objects.filter(sub_category=product.sub_category).exclude(id=id)[:4]
    return render(request, 'product_detail.html', {'product': product, 'related_products': related_products})

def quick_view(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, 'quick_view.html', {'product': product})

def Product_Page(request):
    category = Category.objects.all()
    brand = Brand.objects.all()
    categoryID = request.GET.get('category')
    brandID = request.GET.get('brand')

    products = Product.objects.all()
    if categoryID:
        products = products.filter(sub_category=categoryID).order_by('-id')
    elif brandID:
        products = products.filter(brand=brandID).order_by('-id')

    paginator = Paginator(products, 9)  # Amazon-like: 9 products per page
    page_number = request.GET.get('page')
    try:
        page_obj = paginator.get_page(page_number)
    except EmptyPage:
        page_obj = paginator.get_page(paginator.num_pages)

    context = {
        'category': category,
        'brand': brand,
        'page_obj': page_obj,
    }
    return render(request, 'product.html', context)

@login_required
def admin_dashboard(request):
    if not request.user.is_staff:
        messages.error(request, 'Only admins can access the dashboard.')
        return redirect('Index')
    products_count = Product.objects.count()
    orders_count = Order.objects.count()
    users_count = User.objects.count()
    recent_orders = Order.objects.order_by('-created_at')[:5]
    context = {
        'products_count': products_count,
        'orders_count': orders_count,
        'users_count': users_count,
        'recent_orders': recent_orders,
    }
    return render(request, 'admin_dashboard.html', context)

@login_required
def manage_products(request):
    if not request.user.is_staff:
        messages.error(request, 'Only admins can manage products.')
        return redirect('Index')
    
    products = Product.objects.select_related('sub_category', 'brand').all().order_by('-id')
    paginator = Paginator(products, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            messages.success(request, f'Product {product.name} added successfully!')
            return redirect('manage_products')
        else:
            messages.error(request, 'Error adding product. Please check the form.')
    else:
        form = ProductForm()

    context = {
        'page_obj': page_obj,
        'form': form,
        'categories': Category.objects.all(),  # Add categories to context
    }
    return render(request, 'manage_products.html', context)

@login_required
def add_product(request):
    if not request.user.is_staff:
        messages.error(request, 'Only admins can add products.')
        return redirect('Index')
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            messages.success(request, f'Product {product.name} added successfully!')
            return JsonResponse({'status': 'success', 'message': 'Product added', 'redirect': '/manage-products/'})
        else:
            return JsonResponse({'status': 'error', 'message': 'Form invalid', 'errors': form.errors}, status=400)
    else:
        form = ProductForm()
    context = {
        'form': form,
        'categories': Category.objects.all(),  # Add categories to context
    }
    return render(request, 'add_product.html', context)

@login_required
def edit_product(request, product_id):
    if not request.user.is_staff:
        messages.error(request, 'Only admins can edit products.')
        return redirect('Index')
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f'Product {product.name} updated successfully!')
            return redirect('manage_products')
        else:
            messages.error(request, 'Error updating product. Please check the form.')
    else:
        form = ProductForm(instance=product)
    context = {
        'form': form,
        'product': product,
        'categories': Category.objects.all(),
    }
    return render(request, 'edit_product.html', context)

@login_required
def delete_product(request, product_id):
    if not request.user.is_staff:
        messages.error(request, 'Only admins can delete products.')
        return redirect('Index')
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        product_name = product.name
        product.delete()
        messages.success(request, f'Product {product_name} deleted successfully!')
        return redirect('manage_products')
    return render(request, 'delete_product.html', {'product': product})

@login_required
def bulk_delete_products(request):
    if not request.user.is_staff:
        messages.error(request, 'Only admins can delete products.')
        return redirect('Index')
    if request.method == 'POST':
        product_ids = request.POST.getlist('product_ids')
        if product_ids:
            Product.objects.filter(id__in=product_ids).delete()
            messages.success(request, 'Selected products deleted successfully!')
            return redirect('manage_products')
        else:
            messages.warning(request, 'No products selected for deletion.')
            return redirect('manage_products')
    return redirect('Index')


@login_required
def backup_data(request):
    if not request.user.is_staff:
        messages.error(request, 'Only admins can perform backups.')
        return redirect('Index')
    if request.method == 'POST':
        backup_dir = os.path.join(settings.BASE_DIR, 'backups')
        os.makedirs(backup_dir, exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_file = os.path.join(backup_dir, f'backup_{timestamp}.json')
        try:
            with open(backup_file, 'w') as f:
                management.call_command('dumpdata', '', indent=2, stdout=f)
            messages.success(request, f'Backup created: {os.path.basename(backup_file)}')
            return JsonResponse({'status': 'success', 'message': 'Backup created', 'filename': os.path.basename(backup_file)})
        except Exception as e:
            messages.error(request, f'Error creating backup: {str(e)}')
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return render(request, 'backup_data.html')

@login_required
def restore_data(request):
    if not request.user.is_staff:
        messages.error(request, 'Only admins can restore data.')
        return redirect('Index')
    if request.method == 'POST':
        backup_file = request.FILES.get('backup_file')
        if backup_file:
            fs = FileSystemStorage(location=os.path.join(settings.BASE_DIR, 'backups'))
            filename = fs.save(backup_file.name, backup_file)
            backup_path = os.path.join(fs.location, filename)
            try:
                management.call_command('loaddata', backup_path)
                messages.success(request, 'Data restored successfully!')
                return JsonResponse({'status': 'success', 'message': 'Data restored'})
            except Exception as e:
                messages.error(request, f'Error: {str(e)}')
                return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
            finally:
                fs.delete(filename)
        messages.warning(request, 'No file uploaded.')
        return JsonResponse({'status': 'error', 'message': 'No file provided'}, status=400)
    return render(request, 'restore_data.html')

def Search(request):
    query = request.GET.get('q', '')
    category_id = request.GET.get('category', '')
    brand_id = request.GET.get('brand', '')
    is_ajax = request.GET.get('is_ajax', False)

    products = Product.objects.all()
    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query))
    if category_id:
        products = products.filter(sub_category=category_id)
    if brand_id:
        products = products.filter(brand=brand_id)

    if is_ajax:
        return JsonResponse({
            'products': [{'id': p.id, 'name': p.name, 'image': p.image.url if p.image else ''} for p in products[:5]]
        })

    context = {
        'products': products,
        'query': query,
        'category': Category.objects.all(),
        'brand': Brand.objects.all(),
    }
    return render(request, 'search.html', context)

@login_required
def add_to_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    wishlist, created = Wishlist.objects.get_or_create(user=request.user, product=product)
    if created:
        messages.success(request, 'Added to wishlist')
        return JsonResponse({'status': 'success', 'message': 'Added to wishlist'})
    return JsonResponse({'status': 'error', 'message': 'Already in wishlist'})

@login_required
def remove_from_wishlist(request, id):
    wishlist_item = get_object_or_404(Wishlist, id=id, user=request.user)
    wishlist_item.delete()
    messages.success(request, 'Item removed from wishlist')
    return redirect('wishlist_view')

@login_required
def wishlist_view(request):
    wishlist_items = Wishlist.objects.filter(user=request.user)
    return render(request, 'wishlist.html', {'wishlist_items': wishlist_items})

@login_required
def add_to_cart(request, id):
    product = get_object_or_404(Product, id=id)
    cart, created = Cart.objects.get_or_create(user=request.user, product=product)
    if not created:
        if cart.product.stock >= cart.quantity + 1:
            cart.quantity += 1
            cart.save()
            messages.success(request, 'Quantity increased in cart')
        else:
            messages.error(request, f'Cannot add more. Only {cart.product.stock} in stock.')
    else:
        messages.success(request, 'Added to cart')
    if request.method == 'POST':
        return JsonResponse({'status': 'success', 'message': 'Added to cart'})
    return redirect('cart_detail')

@login_required
def remove_from_cart(request, id):
    cart_item = get_object_or_404(Cart, id=id, user=request.user)
    cart_item.delete()
    messages.success(request, 'Item removed from cart')
    return redirect('cart_detail')

@login_required
def item_increment(request, id):
    cart_item = get_object_or_404(Cart, id=id, user=request.user)
    if cart_item.product.stock >= cart_item.quantity + 1:
        cart_item.quantity += 1
        cart_item.save()
        messages.success(request, 'Quantity increased')
    else:
        messages.error(request, f'Cannot increase quantity. Only {cart_item.product.stock} in stock.')
    return redirect('cart_detail')

@login_required
def item_decrement(request, id):
    cart_item = get_object_or_404(Cart, id=id, user=request.user)
    if cart_item.quantity > 1:
        cart_item.quantity -= 1
        cart_item.save()
        messages.success(request, 'Quantity decreased')
    else:
        cart_item.delete()
        messages.success(request, 'Item removed from cart')
    return redirect('cart_detail')

@login_required
def cart_clear(request):
    Cart.objects.filter(user=request.user).delete()
    messages.success(request, 'Cart cleared')
    return redirect('cart_detail')

@login_required
def cart_detail(request):
    cart_items = Cart.objects.filter(user=request.user).select_related('product')
    total = sum(item.product.price * item.quantity for item in cart_items)
    # Add total for each cart item
    for item in cart_items:
        item.total_price = item.product.price * item.quantity
    return render(request, 'cart/cart_detail.html', {'cart_items': cart_items, 'total': total})

@login_required
def buy_now(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart, created = Cart.objects.get_or_create(user=request.user, product=product)
    if not created:
        if cart.product.stock >= cart.quantity + 1:
            cart.quantity += 1
            cart.save()
    return redirect('checkout')

@login_required
def add_to_compare(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    comparison, created = Comparison.objects.get_or_create(user=request.user, product=product)
    if created:
        messages.success(request, 'Added to comparison')
    else:
        messages.info(request, 'Already in comparison')
    return redirect('compare_view')

@login_required
def remove_from_comparison(request, comparison_id):
    comparison_item = get_object_or_404(Comparison, id=comparison_id, user=request.user)
    comparison_item.delete()
    messages.success(request, 'Item removed from comparison')
    return redirect('compare_view')

@login_required
def compare_view(request):
    comparison_items = Comparison.objects.filter(user=request.user)
    return render(request, 'compare_view.html', {'comparison_items': comparison_items})

def customer_reviews(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    reviews = product.reviews.all()
    return render(request, 'customer_reviews.html', {'product': product, 'reviews': reviews})

def Contact_page(request):
    if request.method == 'POST':
        contact = contact_us(
            name=request.POST.get('name'),
            email=request.POST.get('email'),
            subject=request.POST.get('subject'),
            message=request.POST.get('message'),
        )
        contact.save()
        messages.success(request, 'Your message has been sent!')
    return render(request, 'contact.html')




@login_required
def checkout(request):
    cart_items = Cart.objects.filter(user=request.user).select_related('product')
    if not cart_items:
        messages.warning(request, 'Your cart is empty')
        return redirect('cart_detail')

    if request.method == 'POST':
        address = request.POST.get('address')
        phone = request.POST.get('phone')
        pincode = request.POST.get('pincode')

        if not all([address, phone, pincode]):
            messages.error(request, 'Please fill in all required fields')
            return render(request, 'cart/cart_detail.html', {'cart_items': cart_items})

        # Check stock for all items
        for item in cart_items:
            if item.product.stock < item.quantity:
                messages.error(request, f'Insufficient stock for {item.product.name}')
                return redirect('cart_detail')

        # Create a single order
        total = sum(item.product.price * item.quantity for item in cart_items)
        order = Order.objects.create(
            user=request.user,
            address=address,
            phone=phone,
            pincode=pincode,
            total=total,
            status='Pending'
        )

        # Create order items
        for item in cart_items:
            Order.objects.create(
                order=order,
                product=item.product,
                price=item.product.price,
                quantity=item.quantity,
                total=item.product.price * item.quantity
            )
            item.product.stock -= item.quantity
            item.product.save()

        # Clear cart
        cart_items.delete()
        messages.success(request, 'Order placed successfully!')
        return redirect('My_order')  # Redirect to My_order view

    total = sum(item.product.price * item.quantity for item in cart_items)
    return render(request, 'cart/cart_detail.html', {'cart_items': cart_items, 'total': total})

@login_required
def My_order(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'order.html', {'orders': orders})

def place_order(request):
    if request.method == 'POST':
        order_id = str(uuid.uuid4())
        messages.success(request, 'Order placed successfully!')
        return redirect('order_success', order_id=order_id)
    return render(request, 'place_order.html')

def order_success(request, order_id):
    return render(request, 'order_success.html', {'order_id': order_id})

def signup(request):
    if request.method == 'POST':
        form = UserCreateForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('index')
    else:
        form = UserCreateForm()
    return render(request, 'registration/signup.html', {'form': form})

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your account has been created! Please log in.')
            return redirect('login')
    else:
        form = UserRegisterForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def profile(request):
    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user.profile)
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, 'Your account has been updated!')
            return redirect('profile')
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=request.user.profile)
    return render(request, 'registration/profile.html', {'u_form': u_form, 'p_form': p_form})



logger = logging.getLogger(__name__)

def get_subcategories(request):
    category_id = request.GET.get('category_id')
    logger.info(f"Received category_id: {category_id}")
    if category_id:
        try:
            subcategories = Sub_Category.objects.filter(category_id=category_id).values('id', 'name')
            logger.info(f"Found subcategories: {list(subcategories)}")
            return JsonResponse({'subcategories': list(subcategories)})
        except Sub_Category.DoesNotExist:
            logger.warning(f"No subcategories found for category_id: {category_id}")
            return JsonResponse({'subcategories': []}, status=200)
    logger.warning("No category_id provided")
    return JsonResponse({'subcategories': []}, status=200)

@login_required
def account(request):
    user = request.user
    # Fetch or create user profile
    user_profile, created = UserProfile.objects.get_or_create(user=user)
    # Fetch order history (recent 5 orders)
    orders = Order.objects.filter(user=user).order_by('-created_at')[:5]
    # Fetch cart items count
    cart_items_count = Cart.objects.filter(user=user).count()
    
    context = {
        'user': user,
        'user_profile': user_profile,
        'orders': orders,
        'cart_items_count': cart_items_count,
    }
    return render(request, 'registration/account.html', context)

def logout_view(request):
    auth_logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('login')