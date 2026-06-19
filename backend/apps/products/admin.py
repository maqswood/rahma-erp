from django.contrib import admin
from .models import Unit, Category, Product

@admin.register(Unit)
class UnitAdmin(admin.ModelAdmin):
    list_display = ['name', 'symbol']

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name']

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['product_code', 'name', 'category', 'unit', 'minimum_stock', 'status']
    list_filter = ['status', 'category']
    search_fields = ['product_code', 'name']
