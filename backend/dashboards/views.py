import time
from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Sum, Count, Avg
from django.contrib.auth import get_user_model

from products.models import Product, Category
from orders.models import Order, OrderItem
from orders.views import get_redis_client
from products.services import get_mongo_collection

User = get_user_model()

class SellerAnalyticsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        # Verify if user is seller
        if not request.user.is_seller and not request.user.is_admin:
            return Response({"error": "Access denied. Seller profile required."}, status=status.HTTP_403_FORBIDDEN)
            
        # Mock analytics metrics for the seller
        # In a multi-tenant shop, we would filter by product.seller_id = request.user.id
        total_products = Product.objects.count()
        total_orders_count = Order.objects.filter(is_paid=True).count()
        
        # Calculate revenue
        total_revenue = Order.objects.filter(is_paid=True).aggregate(total=Sum('total_amount'))['total'] or 0.0
        
        # Average rating
        avg_rating = Product.objects.all().aggregate(avg=Avg('rating'))['avg'] or 5.0
        
        # Monthly sales breakdown (Simulation)
        sales_timeline = [
            {"month": "Jan", "sales": int(total_revenue * 0.1)},
            {"month": "Feb", "sales": int(total_revenue * 0.15)},
            {"month": "Mar", "sales": int(total_revenue * 0.2)},
            {"month": "Apr", "sales": int(total_revenue * 0.25)},
            {"month": "May", "sales": int(total_revenue * 0.3)},
        ]
        
        return Response({
            "total_products": total_products,
            "total_orders": total_orders_count,
            "revenue": float(total_revenue),
            "average_rating": round(float(avg_rating), 1),
            "sales_timeline": sales_timeline
        }, status=status.HTTP_200_OK)

class AdminPlatformAnalyticsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        if not request.user.is_admin:
            return Response({"error": "Access denied. Admin credentials required."}, status=status.HTTP_403_FORBIDDEN)
            
        # Collect platform statistics
        total_users = User.objects.count()
        total_sellers = User.objects.filter(is_seller=True).count()
        total_orders = Order.objects.count()
        paid_orders = Order.objects.filter(is_paid=True).count()
        total_gmv = Order.objects.filter(is_paid=True).aggregate(total=Sum('total_amount'))['total'] or 0.0
        
        # System Health States
        postgres_status = "Connected"
        try:
            Product.objects.count()
        except Exception:
            postgres_status = "Disconnected"
            
        redis_status = "Connected"
        r = get_redis_client()
        if r is None:
            redis_status = "Disconnected"
        else:
            try:
                r.ping()
            except Exception:
                redis_status = "Disconnected"
                
        mongo_status = "Connected"
        reviews_col = get_mongo_collection("reviews")
        if reviews_col is None:
            mongo_status = "Disconnected"
            
        return Response({
            "platform_stats": {
                "total_registered_users": total_users,
                "total_registered_sellers": total_sellers,
                "total_orders": total_orders,
                "paid_orders": paid_orders,
                "gross_merchandise_value": float(total_gmv),
            },
            "system_health": {
                "postgresql": postgres_status,
                "redis": redis_status,
                "mongodb": mongo_status,
                "current_server_time": time.time()
            }
        }, status=status.HTTP_200_OK)
