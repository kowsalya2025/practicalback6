from django.shortcuts import render, get_object_or_404
from .models import Category, Product
from orders.models import Order
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect

def home(request):
    products = Product.objects.all()  # Make sure this returns actual products
    categories = Category.objects.all()
    return render(request, 'store/home.html', {'products': products, 'categories': categories})

def category_products(request, slug):
    category = get_object_or_404(Category, slug=slug)
    products = Product.objects.filter(category=category)
    return render(request, 'store/category.html', {'products': products, 'category': category})

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    return render(request, 'store/product_detail.html', {'product': product})

# @login_required
# def add_to_cart(request, product_id):
#     product = Product.objects.get(id=product_id)
#     order_item, created = Order.objects.get_or_create(
#         user=request.user,
#         product=product,
#         ordered=False
#     )
#     return redirect('cart')

@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    # Check if the item already exists in the cart
    order_item, created = Order.objects.get_or_create(
        user=request.user,
        product=product,
        ordered=False
    )

    if not created:
        # If already exists, increase quantity
        order_item.quantity += 1
        order_item.save()

    return redirect('cart')
