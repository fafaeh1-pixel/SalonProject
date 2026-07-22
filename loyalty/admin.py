from django.contrib import admin
from .models import LoyaltyTransaction, Campaign

@admin.register(LoyaltyTransaction)
class LoyaltyTransactionAdmin(admin.ModelAdmin):
    list_display = ['user', 'transaction_type', 'points', 'description', 'created_at']

@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'discount_type', 'discount_value', 'start_date', 'end_date', 'is_active', 'used_count', 'max_uses']
    list_editable = ['is_active']
