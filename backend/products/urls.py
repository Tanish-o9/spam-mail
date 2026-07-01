from django.urls import path
from .views import (
    CategoryListCreateView, 
    ProductListCreateView, 
    ProductDetailView, 
    AddReviewView, 
    AddSpecificationView,
    SmartSearchView
)

urlpatterns = [
    path('', ProductListCreateView.as_view(), name='product_list_create'),
    path('<int:id>/', ProductDetailView.as_view(), name='product_detail'),
    path('categories/', CategoryListCreateView.as_view(), name='category_list_create'),
    path('<int:product_id>/reviews/', AddReviewView.as_view(), name='add_review'),
    path('<int:product_id>/specifications/', AddSpecificationView.as_view(), name='add_specification'),
    path('search/', SmartSearchView.as_view(), name='smart_search'),
]
