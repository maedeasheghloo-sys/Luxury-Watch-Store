from io import BytesIO
from PIL import Image, ImageDraw
from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction
from customers.models import Customer, Wishlist, Comment
from products.models import Brand, Category, Product, ProductColor, ProductImage


def placeholder(label):
    # A generated test fixture, not a photograph of a real watch.
    im = Image.new("RGB", (480, 320), "#e8e8e8")
    draw = ImageDraw.Draw(im)
    draw.ellipse((145, 55, 335, 245), fill="#263849", outline="#999999", width=8)
    draw.line((240, 150, 240, 92), fill="white", width=4)
    draw.line((240, 150, 279, 175), fill="white", width=4)
    draw.text((12, 290), label, fill="#263849")
    buffer = BytesIO()
    im.save(buffer, format="PNG")
    return ContentFile(buffer.getvalue())


class Command(BaseCommand):
    help = "Create repeatable sample catalog data and, optionally, a wishlist for an existing user."

    def add_arguments(self, parser):
        parser.add_argument("--username", help="Existing user who will receive a demo customer profile.")

    @transaction.atomic
    def handle(self, *args, **options):
        brands = {}
        for name in ("Rolex", "Omega", "Cartier"):
            brands[name], _ = Brand.objects.get_or_create(name=name)
        category, _ = Category.objects.get_or_create(slug="diving", defaults={"title": "Diving watches"})
        dress, _ = Category.objects.get_or_create(slug="dress", defaults={"title": "Dress watches"})
        products = []
        for title, slug, brand, cat, price, luxury, special, available, stock in [
            ("Rolex Submariner", "rolex-submariner", "Rolex", category, "12500.00", True, True, True, 4),
            ("Omega Seamaster", "omega-seamaster", "Omega", category, "5500.00", True, True, True, 7),
            ("Cartier Tank", "cartier-tank", "Cartier", dress, "4200.00", True, False, False, 0),
        ]:
            product, created = Product.objects.get_or_create(slug=slug, defaults={
                "title": title, "brand": brands[brand], "category": cat, "price": price,
                "is_luxury": luxury, "is_special": special, "is_available": available, "stash": stock,
                "engine": Product.Engine.AUTOMATIC, "gender": Product.Gender.UNISEX,
                "origin": Product.Origin.SWISS, "strap_material": Product.StrapMaterial.METAL,
                "usage": Product.Usage.CASUAL, "design": Product.Design.CLASSIC,
                "features": {"demo": True}, "description": "Example catalog entry for API practice.",
            })
            if not product.main_image:
                product.main_image.save(f"{slug}.png", placeholder(title))
            if not product.images.exists():
                entry = ProductImage(product=product)
                entry.image.save(f"{slug}-gallery.png", placeholder(title + " gallery"))
            ProductColor.objects.get_or_create(product=product, color="Black", defaults={"hex_code": "#171717"})
            ProductColor.objects.get_or_create(product=product, color="Silver", defaults={"hex_code": "#C0C0C0"})
            products.append(product)
        username = options.get("username")
        if username:
            from django.core.management.base import CommandError
            try:
                user = get_user_model().objects.get(username=username)
            except get_user_model().DoesNotExist:
                raise CommandError("Create this user first via createsuperuser or Django admin.")
            customer, _ = Customer.objects.get_or_create(user=user, defaults={"phone_number": "0000000000"})
            for product in products[:2]:
                Wishlist.objects.get_or_create(customer=customer, product=product)
                Comment.objects.get_or_create(customer=customer, product=product, body="Example review.")
        self.stdout.write(self.style.SUCCESS("Demo catalog ready."))
