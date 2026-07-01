from rest_framework import serializers
from .models import Order, OrderItem, Wishlist
from products.serializers import ProductSerializer

class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    
    class Meta:
        model = OrderItem
        fields = ('id', 'product', 'product_name', 'price', 'quantity')

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = (
            'id', 'user', 'first_name', 'last_name', 'email', 
            'address', 'postal_code', 'city', 'total_amount', 
            'status', 'razorpay_order_id', 'razorpay_payment_id', 
            'is_paid', 'items', 'created_at'
        )

class CheckoutSerializer(serializers.Serializer):
    first_name = serializers.CharField(max_length=50, required=True)
    last_name = serializers.CharField(max_length=50, required=True)
    email = serializers.EmailField(required=True)
    address = serializers.CharField(max_length=250, required=True)
    postal_code = serializers.CharField(max_length=20, required=True)
    city = serializers.CharField(max_length=100, required=True)
    # List of dicts representing cart item details: [{"id": 1, "quantity": 2}, ...]
    cart_items = serializers.ListField(
        child=serializers.DictField(child=serializers.IntegerField()), 
        required=True
    )

class WishlistSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = Wishlist
        fields = ('id', 'product', 'product_id', 'added_at')
