from decimal import Decimal
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient, APIRequestFactory, force_authenticate
from customers.models import Customer, Comment, Wishlist
from customers.views import MyWishlistAPIView
from .models import Brand, Category, Product, ProductColor, ProductImage
from .views import ProductListAPIView, ProductDetailAPIView, LuxurySpecialAPIView


class WatchAPITests(TestCase):
    @classmethod
    def setUpTestData(cls):
        brand = Brand.objects.create(name="Demo")
        cat = Category.objects.create(title="Diving", slug="diving")
        cls.user = get_user_model().objects.create_user(username="alice", email="alice@example.test")
        cls.other = get_user_model().objects.create_user(username="bob")
        cls.customer = Customer.objects.create(user=cls.user, phone_number="123")
        other_customer = Customer.objects.create(user=cls.other, phone_number="456")
        cls.products = []
        for i in range(5):
            p = Product.objects.create(
                title=f"Watch {i}", slug=f"watch-{i}", brand=brand, category=cat,
                price=Decimal(100 * (i + 1)), stash=3, is_available=i != 3,
                is_luxury=i != 4, is_special=i != 2, engine="automatic",
                gender="unisex", origin="swiss", strap_material="metal",
                usage="sport", design="classic", main_image="products/main/demo.png",
            )
            cls.products.append(p)
            ProductImage.objects.create(product=p, image="products/gallery/demo.png")
            ProductColor.objects.create(product=p, color="Black", hex_code="#000000")
            for c in (cls.customer, other_customer):
                Comment.objects.create(customer=c, product=p, body="A review.")
            Wishlist.objects.create(customer=cls.customer if i < 3 else other_customer, product=p)

    def setUp(self):
        self.factory = APIRequestFactory()
        self.api = APIClient()

    def test_list_response_and_constant_query_count(self):
        with self.assertNumQueries(1):
            response = ProductListAPIView.as_view()(self.factory.get("/api/products/"))
        self.assertEqual(len(response.data), 5)
        self.assertEqual(response.data[0]["brand"]["name"], "Demo")
        self.assertEqual(response.data[0]["category"]["name"], "Diving")
        self.assertEqual(response.data[0]["price"], "100.00")

    def test_detail_response_and_click_count(self):
        url = reverse("product-detail", kwargs={"slug": "watch-0"})
        with self.assertNumQueries(5):
            response = ProductDetailAPIView.as_view()(self.factory.get(url), slug="watch-0")
        self.assertEqual(response.data["click_count"], 1)
        self.assertEqual(len(response.data["images"]), 1)
        self.assertEqual(len(response.data["colors"]), 1)
        self.assertEqual(len(response.data["comments"]), 2)
        self.assertIn("features", response.data)
        self.assertEqual(self.api.get(url).data["click_count"], 2)
        self.products[0].refresh_from_db()
        self.assertEqual(self.products[0].click_count, 2)

    def test_missing_product_404(self):
        self.assertEqual(self.api.get(reverse("product-detail", kwargs={"slug": "missing"})).status_code, 404)

    def test_luxury_filters_and_average(self):
        with self.assertNumQueries(2):
            response = LuxurySpecialAPIView.as_view()(self.factory.get("/api/luxury-special/"))
        self.assertEqual(response.data["average_luxury_price"], "250.00")
        self.assertEqual([p["title"] for p in response.data["products"]], ["Watch 0", "Watch 1"])

    def test_empty_average(self):
        Product.objects.update(is_luxury=False)
        response = self.api.get(reverse("luxury-special"))
        self.assertEqual(response.data, {"products": [], "average_luxury_price": None})

    def test_wishlist_auth_and_isolation(self):
        url = reverse("my-wishlist")
        self.assertIn(self.api.get(url).status_code, (401, 403))
        request = self.factory.get(url)
        force_authenticate(request, self.user)
        with self.assertNumQueries(1):
            response = MyWishlistAPIView.as_view()(request)
        self.assertEqual(len(response.data), 3)
        self.assertTrue(all(item["customer"]["username"] == "alice" for item in response.data))
        self.api.force_authenticate(self.other)
        response = self.api.get(url)
        self.assertEqual(len(response.data), 2)
        self.assertTrue(all(item["customer"]["username"] == "bob" for item in response.data))

    def test_wishlist_user_without_customer(self):
        user = get_user_model().objects.create_user(username="no-profile")
        self.api.force_authenticate(user)
        self.assertEqual(self.api.get(reverse("my-wishlist")).data, [])

    def test_wishlist_uniqueness(self):
        from django.db import IntegrityError, transaction
        with self.assertRaises(IntegrityError), transaction.atomic():
            Wishlist.objects.create(customer=self.customer, product=self.products[0])
