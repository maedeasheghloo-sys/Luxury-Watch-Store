from rest_framework import serializers
from products.models import Product
from .models import Customer, Wishlist


class WishlistProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ("title", "slug", "price", "stash", "main_image")


class CustomerSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = Customer
        fields = ("username", "email", "phone_number")


class WishlistSerializer(serializers.ModelSerializer):
    product = WishlistProductSerializer(read_only=True)
    customer = CustomerSerializer(read_only=True)

    class Meta:
        model = Wishlist
        fields = ("product", "customer")
