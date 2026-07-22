from django.contrib import admin
from .models import Appointment, PreServiceForm

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['customer', 'stylist', 'service', 'date', 'start_time', 'status', 'payment_status', 'price']
    list_filter = ['status', 'payment_status', 'date']
    search_fields = ['customer__username', 'stylist__user__username']
    date_hierarchy = 'date'
    list_editable = ['status', 'payment_status']
