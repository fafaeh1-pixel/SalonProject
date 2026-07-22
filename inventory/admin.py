from django.contrib import admin
from .models import Product, ProductCategory, StockTransaction

@admin.register(ProductCategory)
class ProductCategoryAdmin(admin.ModelAdmin):
    list_display = ['name']

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'brand', 'quantity', 'unit', 'min_quantity', 'is_low_stock']
    list_filter = ['category']
    search_fields = ['name', 'brand']

@admin.register(StockTransaction)
class StockTransactionAdmin(admin.ModelAdmin):
    list_display = ['product', 'transaction_type', 'quantity', 'created_at']
