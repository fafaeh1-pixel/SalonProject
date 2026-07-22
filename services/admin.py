from django.contrib import admin
from .models import ServiceCategory, Service

@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active', 'order']
    list_editable = ['is_active', 'order']

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'duration', 'price', 'discount_price', 'is_active', 'is_featured']
    list_filter = ['category', 'is_active', 'is_featured']
    list_editable = ['is_active', 'is_featured']
    search_fields = ['name']
