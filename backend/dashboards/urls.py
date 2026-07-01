from django.urls import path
from .views import SellerAnalyticsView, AdminPlatformAnalyticsView

urlpatterns = [
    path('seller/', SellerAnalyticsView.as_view(), name='seller_analytics'),
    path('admin/', AdminPlatformAnalyticsView.as_view(), name='admin_analytics'),
]
