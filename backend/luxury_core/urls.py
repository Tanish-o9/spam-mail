from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import render

# Simple template views for Frontend Option A
def home_view(request):
    return render(request, 'home.html')

def cart_view(request):
    return render(request, 'cart.html')

def checkout_view(request):
    return render(request, 'checkout.html')

def product_detail_view(request, product_id):
    return render(request, 'product_detail.html', {'product_id': product_id})

def dashboard_view(request):
    return render(request, 'dashboard.html')

urlpatterns = [
    # Admin Interface
    path('admin/', admin.site.urls),
    
    # API endpoints
    path('api/accounts/', include('accounts.urls')),
    path('api/products/', include('products.urls')),
    path('api/orders/', include('orders.urls')),
    path('api/dashboards/', include('dashboards.urls')),
    
    # Frontend Pages (Option A: Django templates)
    path('', home_view, name='home'),
    path('cart/', cart_view, name='cart'),
    path('checkout/', checkout_view, name='checkout'),
    path('product/<str:product_id>/', product_detail_view, name='product_detail'),
    path('dashboard/', dashboard_view, name='dashboard'),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
