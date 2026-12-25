from django.db import models
from core.models import BaseModel, SluggedMixinModel


class Brand(BaseModel):
    name = models.CharField(max_length=100, unique=True)
    meta_title = models.CharField(max_length=255, blank=True)
    meta_description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Category(BaseModel, SluggedMixinModel):
    title = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.title


class Product(BaseModel, SluggedMixinModel):
    class Engine(models.TextChoices):
        AUTOMATIC = "automatic", "Automatic"
        QUARTZ = "quartz", "Quartz"
        MECHANICAL = "mechanical", "Mechanical"

    class Gender(models.TextChoices):
        MEN = "men", "Men"
        WOMEN = "women", "Women"
        UNISEX = "unisex", "Unisex"

    class Origin(models.TextChoices):
        SWISS = "swiss", "Swiss"
        JAPANESE = "japanese", "Japanese"
        GERMAN = "german", "German"
        AMERICAN = "american", "American"
        OTHER = "other", "Other"

    class StrapMaterial(models.TextChoices):
        LEATHER = "leather", "Leather"
        METAL = "metal", "Metal"
        RUBBER = "rubber", "Rubber"
        SILICONE = "silicone", "Silicone"
        OTHER = "other", "Other"

    class Usage(models.TextChoices):
        CASUAL = "casual", "Casual"
        FORMAL = "formal", "Formal"
        SPORT = "sport", "Sport"
        DRESS = "dress", "Dress"
        OTHER = "other", "Other"

    class Design(models.TextChoices):
        CLASSIC = "classic", "Classic"
        MODERN = "modern", "Modern"
        VINTAGE = "vintage", "Vintage"
        MINIMALIST = "minimalist", "Minimalist"
        OTHER = "other", "Other"

    title = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    is_discount = models.BooleanField(default=False)
    is_available = models.BooleanField(default=True)
    is_special = models.BooleanField(default=False)
    is_luxury = models.BooleanField(default=False)
    stash = models.PositiveIntegerField(default=0)
    click_count = models.PositiveIntegerField(default=0)
    engine = models.CharField(max_length=20, choices=Engine.choices)
    gender = models.CharField(max_length=20, choices=Gender.choices)
    origin = models.CharField(max_length=20, choices=Origin.choices)
    strap_material = models.CharField(max_length=20, choices=StrapMaterial.choices)
    usage = models.CharField(max_length=20, choices=Usage.choices)
    design = models.CharField(max_length=20, choices=Design.choices)
    main_image = models.ImageField(upload_to="products/main/")
    features = models.JSONField(default=dict, blank=True)
    description = models.TextField()
    meta_title = models.CharField(max_length=255, blank=True)
    meta_description = models.TextField(blank=True)
    brand = models.ForeignKey(Brand, on_delete=models.PROTECT, related_name="products")
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")

    def __str__(self):
        return self.title


class ProductImage(BaseModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="products/gallery/")

    def __str__(self):
        return f"Image of {self.product.title}"


class ProductColor(BaseModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="colors")
    color = models.CharField(max_length=50)
    hex_code = models.CharField(max_length=7)

    def __str__(self):
        return self.color
