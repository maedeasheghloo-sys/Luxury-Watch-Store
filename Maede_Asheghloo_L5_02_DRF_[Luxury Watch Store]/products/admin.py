from django.contrib import admin
from .models import Brand, Category, Product, ProductImage, ProductColor


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("title",)}


class ImageInline(admin.TabularInline):
    model = ProductImage
    extra = 0


class ColorInline(admin.TabularInline):
    model = ProductColor
    extra = 0


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("title", "brand", "category", "price", "stash", "is_available", "click_count")
    list_select_related = ("brand", "category")
    list_filter = ("is_luxury", "is_special", "is_available")
    search_fields = ("title", "brand__name")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [ImageInline, ColorInline]


admin.site.register(ProductImage)
admin.site.register(ProductColor)
