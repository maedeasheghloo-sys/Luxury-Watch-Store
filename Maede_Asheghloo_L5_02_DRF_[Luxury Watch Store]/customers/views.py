from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Wishlist
from .serializers import WishlistSerializer


class MyWishlistAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        items = Wishlist.objects.filter(customer__user=request.user).select_related( "customer__user", "product").order_by("pk")
        return Response(WishlistSerializer(items, many=True, context={"request": request}).data)
