import json
import redis
from django.conf import settings
from django.shortcuts import get_object_or_404
from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
import razorpay

from .models import Order, OrderItem, Wishlist
from .serializers import CheckoutSerializer, OrderSerializer, WishlistSerializer
from products.models import Product

# Initialize Redis connection with fallback
def get_redis_client():
    try:
        # Settings cache default client
        return redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)
    except Exception as e:
        print(f"[Redis Connection Error] {e}. Falling back to mock in-memory cart store.")
        return None

# Mock in-memory cart for fallback
_mock_carts = {}

class CartAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def get_cart_key(self, request):
        if request.user.is_authenticated:
            return f"cart:user:{request.user.id}"
        # Fallback to session key or IP / mock guest
        session_key = request.session.session_key or "guest_session"
        return f"cart:session:{session_key}"

    def get(self, request):
        key = self.get_cart_key(request)
        redis_client = get_redis_client()
        cart_items = {}
        
        if redis_client:
            try:
                cart_items = redis_client.hgetall(key)
            except Exception as e:
                print(f"[Redis Cart Get Error] {e}")
        else:
            cart_items = _mock_carts.get(key, {})
            
        # Parse cart items with details
        detailed_items = []
        total_price = 0.0
        
        for prod_id, qty in cart_items.items():
            try:
                product = Product.objects.get(id=int(prod_id))
                qty = int(qty)
                subtotal = float(product.price) * qty
                total_price += subtotal
                detailed_items.append({
                    "product_id": product.id,
                    "name": product.name,
                    "price": float(product.price),
                    "image_url": product.image_url or (product.image.url if product.image else None),
                    "quantity": qty,
                    "subtotal": subtotal
                })
            except Product.DoesNotExist:
                # Remove stale items
                if redis_client:
                    redis_client.hdel(key, prod_id)
                else:
                    _mock_carts[key].pop(prod_id, None)

        return Response({
            "cart": detailed_items,
            "total_price": total_price
        }, status=status.HTTP_200_OK)

    def post(self, request):
        product_id = request.data.get('product_id')
        quantity = int(request.data.get('quantity', 1))
        
        if not product_id:
            return Response({"error": "Product ID required"}, status=status.HTTP_400_BAD_REQUEST)
            
        product = get_object_or_404(Product, id=product_id)
        key = self.get_cart_key(request)
        redis_client = get_redis_client()
        
        if redis_client:
            try:
                current_qty = redis_client.hget(key, product.id)
                new_qty = quantity if not current_qty else int(current_qty) + quantity
                if new_qty <= 0:
                    redis_client.hdel(key, product.id)
                else:
                    redis_client.hset(key, product.id, new_qty)
            except Exception as e:
                print(f"[Redis Cart Add Error] {e}")
        else:
            if key not in _mock_carts:
                _mock_carts[key] = {}
            current_qty = _mock_carts[key].get(str(product.id), 0)
            new_qty = quantity + int(current_qty)
            if new_qty <= 0:
                _mock_carts[key].pop(str(product.id), None)
            else:
                _mock_carts[key][str(product.id)] = new_qty

        return Response({"message": "Cart updated successfully"}, status=status.HTTP_200_OK)

    def delete(self, request):
        product_id = request.data.get('product_id')
        key = self.get_cart_key(request)
        
        if not product_id:
            # Clear entire cart
            redis_client = get_redis_client()
            if redis_client:
                redis_client.delete(key)
            else:
                _mock_carts[key] = {}
            return Response({"message": "Cart cleared successfully"}, status=status.HTTP_200_OK)

        redis_client = get_redis_client()
        if redis_client:
            redis_client.hdel(key, product_id)
        else:
            if key in _mock_carts:
                _mock_carts[key].pop(str(product_id), None)
                
        return Response({"message": "Item removed from cart"}, status=status.HTTP_200_OK)

class WishlistAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        items = Wishlist.objects.filter(user=request.user)
        serializer = WishlistSerializer(items, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = WishlistSerializer(data=request.data)
        if serializer.is_valid():
            prod_id = serializer.validated_data['product_id']
            product = get_object_or_404(Product, id=prod_id)
            wishlist_item, created = Wishlist.objects.get_or_create(user=request.user, product=product)
            if created:
                return Response({"message": "Product added to wishlist"}, status=status.HTTP_201_CREATED)
            return Response({"message": "Product already in wishlist"}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request):
        product_id = request.data.get('product_id')
        if not product_id:
            return Response({"error": "product_id required"}, status=status.HTTP_400_BAD_REQUEST)
        item = Wishlist.objects.filter(user=request.user, product_id=product_id)
        if item.exists():
            item.delete()
            return Response({"message": "Product removed from wishlist"}, status=status.HTTP_200_OK)
        return Response({"error": "Item not found in wishlist"}, status=status.HTTP_404_NOT_FOUND)

class CheckoutAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = CheckoutSerializer(data=request.data)
        if serializer.is_valid():
            cart_items = serializer.validated_data['cart_items']
            total = 0.0
            order_items_to_create = []
            
            # Verify and aggregate total
            for item in cart_items:
                product_id = item.get('product_id')
                qty = item.get('quantity', 1)
                product = get_object_or_404(Product, id=product_id)
                total += float(product.price) * qty
                order_items_to_create.append((product, product.price, qty))
            
            # Save base order
            order = Order.objects.create(
                user=request.user,
                first_name=serializer.validated_data['first_name'],
                last_name=serializer.validated_data['last_name'],
                email=serializer.validated_data['email'],
                address=serializer.validated_data['address'],
                postal_code=serializer.validated_data['postal_code'],
                city=serializer.validated_data['city'],
                total_amount=total,
                status='pending'
            )
            
            # Create sub items
            for product, price, qty in order_items_to_create:
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    price=price,
                    quantity=qty
                )
            
            # Initialize Razorpay SDK Client
            razorpay_order_id = f"rzp_mock_{order.id}"
            razorpay_key = settings.RAZORPAY_KEY_ID
            
            # Call actual Razorpay API if credentials set up
            if not razorpay_key.startswith("rzp_test_luxury_key"):
                try:
                    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
                    # Amount in Razorpay is in paise (1 INR = 100 paise)
                    data = {
                        "amount": int(total * 100),
                        "currency": "INR",
                        "receipt": f"receipt_order_{order.id}",
                        "payment_capture": 1
                    }
                    razorpay_order = client.order.create(data=data)
                    razorpay_order_id = razorpay_order['id']
                except Exception as e:
                    print(f"[Razorpay Setup Error] {e}. Falling back to mock Razorpay order.")
            
            order.razorpay_order_id = razorpay_order_id
            order.save()
            
            return Response({
                "message": "Order created successfully",
                "order_id": order.id,
                "total_amount": total,
                "razorpay_order_id": razorpay_order_id,
                "razorpay_key_id": razorpay_key
            }, status=status.HTTP_201_CREATED)
            
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class PaymentVerificationAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        order_id = request.data.get('order_id')
        razorpay_payment_id = request.data.get('razorpay_payment_id')
        razorpay_signature = request.data.get('razorpay_signature')
        
        order = get_object_or_404(Order, id=order_id, user=request.user)
        
        # Check for development/mock mode bypass
        if razorpay_payment_id and razorpay_payment_id.startswith("pay_mock_"):
            order.is_paid = True
            order.status = 'paid'
            order.razorpay_payment_id = razorpay_payment_id
            order.save()
            
            # Clear user cart on successful order payment
            cart_key = f"cart:user:{request.user.id}"
            redis_client = get_redis_client()
            if redis_client:
                redis_client.delete(cart_key)
            else:
                _mock_carts[cart_key] = {}
                
            return Response({
                "status": "success",
                "message": "Payment verified (Mock mode bypass). Order updated to Paid."
            }, status=status.HTTP_200_OK)
            
        # Real verification using Razorpay client utilities
        razorpay_key = settings.RAZORPAY_KEY_ID
        if not razorpay_key.startswith("rzp_test_luxury_key"):
            try:
                client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
                params_dict = {
                    'razorpay_order_id': order.razorpay_order_id,
                    'razorpay_payment_id': razorpay_payment_id,
                    'razorpay_signature': razorpay_signature
                }
                client.utility.verify_payment_signature(params_dict)
                
                # If no exception, verification passed
                order.is_paid = True
                order.status = 'paid'
                order.razorpay_payment_id = razorpay_payment_id
                order.razorpay_signature = razorpay_signature
                order.save()
                
                # Clear Redis Cart
                cart_key = f"cart:user:{request.user.id}"
                redis_client = get_redis_client()
                if redis_client:
                    redis_client.delete(cart_key)
                
                return Response({
                    "status": "success",
                    "message": "Payment verified successfully"
                }, status=status.HTTP_200_OK)
            except Exception as e:
                return Response({
                    "status": "failed",
                    "error": f"Signature verification failed: {e}"
                }, status=status.HTTP_400_BAD_REQUEST)
                
        return Response({"error": "Missing signature or invalid keys configuration"}, status=status.HTTP_400_BAD_REQUEST)

class UserOrdersAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        orders = Order.objects.filter(user=request.user).order_by('-created_at')
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
