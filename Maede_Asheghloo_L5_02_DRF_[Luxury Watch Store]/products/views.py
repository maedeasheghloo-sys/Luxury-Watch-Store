from django.db.models import Avg, F, Prefetch
from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView
from customers.models import Comment
from .models import Product
from .serializers import ProductListSerializer, ProductDetailSerializer, LuxurySpecialSerializer


class ProductListAPIView(APIView):
    def get(self, request):
        products = Product.objects.select_related("brand", "category").order_by("pk")
        return Response(ProductListSerializer(products, many=True, context={"request": request}).data)


class ProductDetailAPIView(APIView):
    def get(self, request, slug):
        # A single atomic SQL UPDATE prevents lost increments on concurrent requests.
        updated = Product.objects.filter(slug=slug).update(click_count=F("click_count") + 1)
        if not updated:
            from rest_framework.exceptions import NotFound
            raise NotFound("Product not found.")
        queryset = Product.objects.select_related("brand", "category").prefetch_related(
            "images", "colors", Prefetch("comments", queryset=Comment.objects.select_related("customer__user").order_by("pk")),)
        product = get_object_or_404(queryset, slug=slug)
        return Response(ProductDetailSerializer(product, context={"request": request}).data)


class LuxurySpecialAPIView(APIView):
    def get(self, request):
        luxury = Product.objects.filter(is_luxury=True)
        average = luxury.aggregate(average=Avg("price"))["average"]
        products = luxury.filter(is_special=True, is_available=True).order_by("pk")
        return Response(LuxurySpecialSerializer({"products": products, "average_luxury_price": average}).data)
