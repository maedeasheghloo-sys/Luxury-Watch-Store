from django.urls import path
from .views import MyWishlistAPIView

urlpatterns = [path("me/wishlist/", MyWishlistAPIView.as_view(), name="my-wishlist")]
