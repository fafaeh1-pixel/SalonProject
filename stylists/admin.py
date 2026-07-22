from django.contrib import admin
from .models import Stylist, WorkSchedule, DayOff

class WorkScheduleInline(admin.TabularInline):
    model = WorkSchedule
    extra = 7

@admin.register(Stylist)
class StylistAdmin(admin.ModelAdmin):
    list_display = ['user', 'experience_years', 'rating', 'is_available']
    inlines = [WorkScheduleInline]

@admin.register(DayOff)
class DayOffAdmin(admin.ModelAdmin):
    list_display = ['stylist', 'date', 'reason']
    list_filter = ['stylist']
