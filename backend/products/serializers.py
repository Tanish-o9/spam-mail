from rest_framework import serializers
from .models import Category, Product
from .services import get_product_reviews, get_product_specification

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ('id', 'name', 'slug', 'description', 'image')

class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    reviews = serializers.SerializerMethodField()
    specifications = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = (
            'id', 'name', 'slug', 'category', 'category_name', 
            'price', 'stock', 'description', 'image', 'image_url', 
            'rating', 'is_bestseller', 'discount_percentage', 
            'sub_category', 'brand', 'reviews', 'specifications', 'created_at'
        )

    def get_reviews(self, obj):
        return get_product_reviews(obj.id)

    def get_specifications(self, obj):
        return get_product_specification(obj.id)

class AddReviewSerializer(serializers.Serializer):
    rating = serializers.FloatField(min_value=1.0, max_value=5.0, required=True)
    comment = serializers.CharField(max_length=1000, required=True)
    media = serializers.ListField(
        child=serializers.DictField(child=serializers.CharField()), 
        required=False, 
        default=[]
    )
