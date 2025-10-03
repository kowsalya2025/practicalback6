from django.shortcuts import render, redirect, get_object_or_404
from store.models import Product
from .models import Order
from django.conf import settings
import razorpay
from xhtml2pdf import pisa
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.template.loader import get_template
from decimal import Decimal


client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

@login_required
def cart(request):
    orders = Order.objects.filter(user=request.user, ordered=False)
    total = sum(order.total_price for order in orders)
    return render(request, 'orders/cart.html', {'orders': orders, 'total': total})

@login_required
def checkout(request):
    orders = Order.objects.filter(user=request.user, ordered=False)
    if not orders:
        return redirect('cart')
    
    total_amount = int(sum(order.total_price for order in orders) * 100)  # in paise
    payment_order = client.order.create(dict(amount=total_amount, currency='INR', payment_capture='1'))

    context = {
        'orders': orders,
        'total': total_amount / 100,
        'payment_order': payment_order,
        'RAZORPAY_KEY_ID': settings.RAZORPAY_KEY_ID
    }
    return render(request, 'orders/checkout.html', context)

@login_required
def payment(request):
    if request.method == "POST":
        order_id = request.POST.get('order_id')
        orders = Order.objects.filter(user=request.user, ordered=False)
        orders.update(ordered=True)
        return redirect('invoice', order_id=orders.first().id)




def invoice(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    # Use Decimal for calculations
    tax_rate = Decimal('0.18')  # 18% GST
    tax_amount = (order.total_price * tax_rate).quantize(Decimal('0.01'))  # round to 2 decimals
    grand_total = (order.total_price + tax_amount).quantize(Decimal('0.01'))

    context = {
        'order': order,
        'tax_amount': tax_amount,
        'grand_total': grand_total
    }
    return render(request, 'orders/invoice.html', context)




@login_required
def invoice_pdf(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    template = get_template('orders/invoice.html')
    html = template.render({'order': order})
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="invoice_{order.id}.pdf"'
    pisa_status = pisa.CreatePDF(html, dest=response)
    if pisa_status.err:
        return HttpResponse("Error generating PDF")
    return response

@login_required
def checkout(request):
    orders = Order.objects.filter(user=request.user, ordered=False)
    if not orders:
        return redirect('cart')
    total = sum(order.total_price for order in orders)
    return render(request, 'orders/checkout_dummy.html', {'orders': orders, 'total': total})


@login_required
def payment_success(request):
    # Get the latest unpaid order for this user
    orders = Order.objects.filter(user=request.user, ordered=False)

    if not orders.exists():
        # No unpaid order, redirect to cart or home
        return redirect('cart')  # or 'home'

    latest_order = orders.last()  # pick one order
    latest_order.ordered = True   # mark as paid
    latest_order.save()

    return render(request, 'orders/payment_success.html', {'order': latest_order})