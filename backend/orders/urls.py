from django.urls import path
from .views import (
    CartAPIView, 
    WishlistAPIView, 
    CheckoutAPIView, 
    PaymentVerificationAPIView,
    UserOrdersAPIView
)

urlpatterns = [
    path('cart/', CartAPIView.as_view(), name='cart_api'),
    path('wishlist/', WishlistAPIView.as_view(), name='wishlist_api'),
    path('checkout/', CheckoutAPIView.as_view(), name='checkout_api'),
    path('verify-payment/', PaymentVerificationAPIView.as_view(), name='verify_payment_api'),
    path('history/', UserOrdersAPIView.as_view(), name='user_orders_api'),
]
