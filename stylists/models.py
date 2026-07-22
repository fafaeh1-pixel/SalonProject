from django.db import models
from accounts.models import User
from services.models import Service


class Stylist(models.Model):
    """پروفایل آرایشگر"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='stylist_profile')
    bio = models.TextField(blank=True, verbose_name='بیوگرافی')
    specialties = models.ManyToManyField(Service, blank=True, verbose_name='تخصص‌ها')
    experience_years = models.PositiveIntegerField(default=0, verbose_name='سال‌های تجربه')
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00, verbose_name='امتیاز')
    total_reviews = models.PositiveIntegerField(default=0, verbose_name='تعداد نظرات')
    is_available = models.BooleanField(default=True, verbose_name='در دسترس')

    class Meta:
        verbose_name = 'آرایشگر'
        verbose_name_plural = 'آرایشگران'

    def __str__(self):
        return f"{self.user.get_full_name()} - آرایشگر"


class WorkSchedule(models.Model):
    """برنامه کاری آرایشگر"""
    DAYS = (
        (0, 'شنبه'),
        (1, 'یکشنبه'),
        (2, 'دوشنبه'),
        (3, 'سه‌شنبه'),
        (4, 'چهارشنبه'),
        (5, 'پنج‌شنبه'),
        (6, 'جمعه'),
    )
    stylist = models.ForeignKey(Stylist, on_delete=models.CASCADE, related_name='schedules')
    day_of_week = models.IntegerField(choices=DAYS, verbose_name='روز هفته')
    start_time = models.TimeField(verbose_name='ساعت شروع')
    end_time = models.TimeField(verbose_name='ساعت پایان')
    is_off = models.BooleanField(default=False, verbose_name='تعطیل')

    class Meta:
        verbose_name = 'برنامه کاری'
        verbose_name_plural = 'برنامه‌های کاری'
        unique_together = ['stylist', 'day_of_week']

    def __str__(self):
        return f"{self.stylist} - {self.get_day_of_week_display()}"


class DayOff(models.Model):
    """روزهای مرخصی"""
    stylist = models.ForeignKey(Stylist, on_delete=models.CASCADE, related_name='days_off')
    date = models.DateField(verbose_name='تاریخ')
    reason = models.CharField(max_length=200, blank=True, verbose_name='دلیل')

    class Meta:
        verbose_name = 'روز مرخصی'
        verbose_name_plural = 'روزهای مرخصی'
