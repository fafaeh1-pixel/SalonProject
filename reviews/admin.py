from django.contrib import admin
from .models import Review

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['customer', 'stylist', 'rating', 'is_approved', 'created_at']
    list_filter = ['is_approved', 'rating']
    list_editable = ['is_approved']
    actions = ['approve_reviews']

    def approve_reviews(self, request, queryset):
        queryset.update(is_approved=True)
        # به‌روزرسانی امتیاز آرایشگر
        for review in queryset:
            stylist = review.stylist
            approved = stylist.reviews.filter(is_approved=True)
            stylist.rating = approved.aggregate(__import__('django.db.models', fromlist=['Avg']).Avg('rating'))['rating__avg'] or 0
            stylist.total_reviews = approved.count()
            stylist.save()
    approve_reviews.short_description = 'تأیید نظرات انتخاب شده'
