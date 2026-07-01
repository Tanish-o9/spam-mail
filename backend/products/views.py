import requests
from django.shortcuts import get_object_or_404
from django.conf import settings
from rest_framework import status, permissions, generics
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer, AddReviewSerializer
from .services import add_product_review, add_product_specification

class CategoryListCreateView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]

class ProductListCreateView(generics.ListCreateAPIView):
    queryset = Product.objects.all().order_by('-created_at')
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = super().get_queryset()
        category_slug = self.request.query_params.get('category', None)
        search_query = self.request.query_params.get('search', None)

        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        if search_query:
            # Simple fallback search
            queryset = queryset.filter(name__icontains=search_query) | queryset.filter(description__icontains=search_query)
            
        return queryset

class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'id'

class AddReviewView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, product_id):
        product = get_object_or_404(Product, id=product_id)
        serializer = AddReviewSerializer(data=request.data)
        
        if serializer.is_valid():
            rating = serializer.validated_data['rating']
            comment = serializer.validated_data['comment']
            media = serializer.validated_data.get('media', [])
            
            # Save review in MongoDB
            add_product_review(
                product_id=product.id,
                email=request.user.email,
                first_name=request.user.first_name or request.user.email.split('@')[0],
                rating=rating,
                comment=comment,
                media_urls=media
            )
            
            # Update product rating average in PostgreSQL
            # (In production, run aggregations, for dev we do a simple rolling calculation)
            all_reviews = ProductSerializer(product).data['reviews']
            if all_reviews:
                total_ratings = sum([r['rating'] for r in all_reviews])
                product.rating = round(total_ratings / len(all_reviews), 2)
            else:
                product.rating = rating
            product.save()

            return Response({
                "message": "Review added successfully",
                "product_rating": product.rating
            }, status=status.HTTP_201_CREATED)
            
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class AddSpecificationView(APIView):
    permission_classes = [permissions.AllowAny]  # Let seller dashboard update it

    def post(self, request, product_id):
        product = get_object_or_404(Product, id=product_id)
        specs = request.data.get('specifications', {})
        
        if not isinstance(specs, dict):
            return Response({"error": "specifications must be a JSON dictionary object"}, status=status.HTTP_400_BAD_REQUEST)
            
        add_product_specification(product.id, specs)
        return Response({"message": "Specifications updated successfully"}, status=status.HTTP_200_OK)

class SmartSearchView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        query = request.query_params.get('q', '')
        search_type = request.query_params.get('type', 'text') # text, voice, image
        
        # Try contacting FastAPI microservice for AI Semantic search
        try:
            # FastAPI port from env defaults to 8001
            fastapi_url = f"http://127.0.0.1:8001/api/search"
            response = requests.get(fastapi_url, params={"q": query, "type": search_type}, timeout=3.0)
            if response.status_code == 200:
                ai_results = response.json()
                # If FastAPI returns products lists, extract primary matching primary keys from PostgreSQL
                product_ids = ai_results.get("product_ids", [])
                if product_ids:
                    products = Product.objects.filter(id__in=product_ids)
                    serializer = ProductSerializer(products, many=True)
                    return Response({
                        "source": "AI Semantic Search",
                        "results": serializer.data
                    }, status=status.HTTP_200_OK)
        except Exception as e:
            print(f"[Smart Search Error] Could not connect to FastAPI AI Microservice: {e}. Falling back to PostgreSQL DB regex search.")

        # Fallback search matching SQL ILIKE
        products = Product.objects.filter(name__icontains=query) | Product.objects.filter(description__icontains=query)
        serializer = ProductSerializer(products, many=True)
        return Response({
            "source": "Database Text Query (Fallback)",
            "results": serializer.data
        }, status=status.HTTP_200_OK)
