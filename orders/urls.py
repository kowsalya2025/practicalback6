from django.urls import path
from . import views

urlpatterns = [
    path('cart/', views.cart, name='cart'),
    path('checkout/', views.checkout, name='checkout'),
  path('payment-success/', views.payment_success, name='payment_success'),
    path('invoice/<int:order_id>/', views.invoice, name='invoice')
]
