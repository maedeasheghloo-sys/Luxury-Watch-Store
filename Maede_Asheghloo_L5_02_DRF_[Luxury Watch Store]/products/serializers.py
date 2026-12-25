from rest_framework import serializers
from .models import Brand, Category, Product, ProductImage, ProductColor
from customers.models import Comment


class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = ("name",)


class CategorySerializer(serializers.ModelSerializer):
    # The assignment requests category.name; the actual model uses title.
    name = serializers.CharField(source="title", read_only=True)

    class Meta:
        model = Category
        fields = ("name",)


class ProductListSerializer(serializers.ModelSerializer):
    brand = BrandSerializer(read_only=True)
    category = CategorySerializer(read_only=True)

    class Meta:
        model = Product
        fields = ("id", "title", "slug", "price", "brand", "category", "is_available", "stash")


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ("id", "image", "created_at", "updated_at")


class ProductColorSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductColor
        fields = ("id", "color", "hex_code", "created_at", "updated_at")


class CommentSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="customer.user.username", read_only=True)

    class Meta:
        model = Comment
        fields = ("id", "username", "body", "created_at", "updated_at")


class ProductDetailSerializer(serializers.ModelSerializer):
    brand = BrandSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    colors = ProductColorSerializer(many=True, read_only=True)
    comments = CommentSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = (
            "id", "created_at", "updated_at", "title", "slug", "price",
            "is_discount", "is_available", "is_special", "is_luxury",
            "stash", "click_count", "engine", "gender", "origin",
            "strap_material", "usage", "design", "main_image", "features",
            "description", "meta_title", "meta_description", "brand", "category",
            "images", "colors", "comments",
        )


class LuxuryProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ("title", "price", "gender", "strap_material", "engine")


class LuxurySpecialSerializer(serializers.Serializer):
    products = LuxuryProductSerializer(many=True)
    average_luxury_price = serializers.DecimalField(max_digits=12, decimal_places=2, allow_null=True)
