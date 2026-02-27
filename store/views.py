from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from .forms import CustomerRegistrationForm, FarmerRegistrationForm, ProductForm
from .models import Product, Category, Order, OrderItem
from django.contrib import messages
from .cart import Cart
from django.db.models import Q

# Authentication Views
def customer_register(request):
    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.username}! Your account has been created.')
            return redirect('index')
    else:
        form = CustomerRegistrationForm()
    return render(request, 'store/register.html', {'form': form, 'title': 'Customer Registration'})

def farmer_register(request):
    if request.method == 'POST':
        form = FarmerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome Farmer {user.username}! You can now add products.')
            return redirect('farmer_dashboard')
    else:
        form = FarmerRegistrationForm()
    return render(request, 'store/register.html', {'form': form, 'title': 'Farmer Registration'})

@login_required
def login_success(request):
    """
    Redirects users based on their role after successful login.
    """
    if request.user.is_farmer:
        return redirect('farmer_dashboard')
    else:
        return redirect('index')

def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('index')

# Store Views
def index(request):
    query = request.GET.get('q')
    category_slug = request.GET.get('category')
    
    products = Product.objects.all().order_by('-created_at')
    categories = Category.objects.all()
    
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )
    
    if category_slug:
        products = products.filter(category__slug=category_slug)
        
    return render(request, 'store/index.html', {
        'products': products,
        'categories': categories,
        'query': query,
        'category_slug': category_slug
    })

# Farmer Views
@login_required
def farmer_dashboard(request):
    if not request.user.is_farmer:
        return redirect('index')
    products = Product.objects.filter(farmer=request.user).order_by('-created_at')
    
    # Get order items for this farmer's products
    # Added select_related to avoid N+1 queries and included total_price calculation in template-friendly way
    farmer_order_items = OrderItem.objects.filter(product__farmer=request.user).select_related('order', 'product', 'order__customer').order_by('-order__created_at')
    
    return render(request, 'store/farmer_dashboard.html', {
        'products': products,
        'order_items': farmer_order_items
    })

@login_required
def add_product(request):
    if not request.user.is_farmer:
        return redirect('index')
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.farmer = request.user
            product.save()
            messages.success(request, f'Product "{product.name}" added successfully!')
            return redirect('farmer_dashboard')
    else:
        form = ProductForm()
    return render(request, 'store/add_product.html', {'form': form})

# Cart Views
def cart_add(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.add(product=product)
    messages.success(request, f'"{product.name}" added to cart.')
    return redirect('cart_detail')

def cart_remove(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    messages.info(request, f'"{product.name}" removed from cart.')
    return redirect('cart_detail')

def cart_detail(request):
    cart = Cart(request)
    return render(request, 'store/cart.html', {'cart': cart})

# Checkout & Orders
@login_required
def checkout(request):
    cart = Cart(request)
    if len(cart) == 0:
        messages.warning(request, "Your cart is empty.")
        return redirect('index')
    
    if request.method == 'POST':
        order = Order.objects.create(
            customer=request.user,
            total_amount=cart.get_total_price(),
            shipping_address=request.POST.get('address', request.user.address)
        )
        
        for item in cart:
            product = item['product']
            quantity = item['quantity']
            
            if product.stock_quantity >= quantity:
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=quantity,
                    price_at_purchase=item['price']
                )
                product.stock_quantity -= quantity
                product.save()
            else:
                messages.error(request, f"Sorry, {product.name} is out of stock.")
                order.delete()
                return redirect('cart_detail')
        
        cart.clear()
        messages.success(request, "Order placed successfully! Support local farmers.")
        return redirect('order_history')
    
    return render(request, 'store/checkout.html', {'cart': cart})

@login_required
def order_history(request):
    orders = Order.objects.filter(customer=request.user).order_by('-created_at')
    return render(request, 'store/order_history.html', {'orders': orders})

@login_required
def update_order_item_status(request, item_id, status):
    if not request.user.is_farmer:
        return redirect('index')
    
    order_item = get_object_or_404(OrderItem, id=item_id, product__farmer=request.user)
    
    if status in dict(OrderItem.ITEM_STATUS_CHOICES):
        order_item.status = status
        order_item.save()
        messages.success(request, f"Order item status updated to {status}.")
        
        # Optionally update the parent Order status if all items are processed
        order = order_item.order
        if status == 'Accepted' and order.status == 'Pending':
            order.status = 'Processing'
            order.save()
        elif status == 'Delivered':
            if all(item.status == 'Delivered' for item in order.items.all()):
                order.status = 'Delivered'
                order.save()
    
    return redirect('farmer_dashboard')
