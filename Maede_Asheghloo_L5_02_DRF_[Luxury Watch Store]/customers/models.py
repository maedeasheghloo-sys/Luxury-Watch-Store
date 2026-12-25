from django.db import models
from django.conf import settings
from core.models import BaseModel
from products.models import Product


class Customer(BaseModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="customer")
    phone_number = models.CharField(max_length=20)

    def __str__(self):
        return self.user.get_username()


class Wishlist(BaseModel):
    customer = models.ForeignKey("Customer", on_delete=models.CASCADE, related_name="wishlists")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="wishlists")

    class Meta:
        unique_together = ("customer", "product")

    def __str__(self):
        return f"{self.customer.user.username}'s wishlist for {self.product.title}"


class Comment(BaseModel):
    customer = models.ForeignKey("Customer", on_delete=models.CASCADE, related_name="comments")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="comments")
    body = models.TextField(max_length=1000)

    def __str__(self):
        return f"Comment by {self.customer.user.username} on {self.product.title}"
