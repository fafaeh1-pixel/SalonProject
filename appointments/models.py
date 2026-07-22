from django.db import models
from accounts.models import User
from services.models import Service
from stylists.models import Stylist


class Appointment(models.Model):
    """رزرو نوبت"""
    STATUS_CHOICES = (
        ('pending', 'در انتظار تأیید'),
        ('confirmed', 'تأیید شده'),
        ('in_progress', 'در حال انجام'),
        ('completed', 'انجام شده'),
        ('cancelled', 'لغو شده'),
        ('no_show', 'حاضر نشد'),
    )
    PAYMENT_STATUS = (
        ('unpaid', 'پرداخت نشده'),
        ('paid', 'پرداخت شده'),
        ('refunded', 'بازگشت داده شده'),
    )

    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='appointments', verbose_name='مشتری')
    stylist = models.ForeignKey(Stylist, on_delete=models.CASCADE, related_name='appointments', verbose_name='آرایشگر')
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='appointments', verbose_name='خدمت')
    date = models.DateField(verbose_name='تاریخ')
    start_time = models.TimeField(verbose_name='ساعت شروع')
    end_time = models.TimeField(verbose_name='ساعت پایان')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='وضعیت')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='unpaid', verbose_name='وضعیت پرداخت')
    price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name='قیمت پرداخت شده')
    discount_amount = models.DecimalField(max_digits=10, decimal_places=0, default=0, verbose_name='مقدار تخفیف')
    loyalty_points_used = models.PositiveIntegerField(default=0, verbose_name='امتیاز استفاده شده')
    notes = models.TextField(blank=True, verbose_name='یادداشت مشتری')
    stylist_notes = models.TextField(blank=True, verbose_name='یادداشت آرایشگر')
    reminder_sent = models.BooleanField(default=False, verbose_name='یادآوری ارسال شد')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'نوبت'
        verbose_name_plural = 'نوبت‌ها'
        ordering = ['-date', '-start_time']

    def __str__(self):
        return f"{self.customer.get_full_name()} - {self.service.name} - {self.date}"

    @property
    def final_price(self):
        return self.price - self.discount_amount


class PreServiceForm(models.Model):
    """فرم دیجیتال قبل از خدمت"""
    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE, related_name='pre_form')
    has_allergy = models.BooleanField(default=False, verbose_name='آلرژی دارد')
    allergy_details = models.TextField(blank=True, verbose_name='جزئیات آلرژی')
    skin_conditions = models.TextField(blank=True, verbose_name='وضعیت پوست')
    recent_treatments = models.TextField(blank=True, verbose_name='درمان‌های اخیر')
    signature = models.TextField(blank=True, verbose_name='امضای دیجیتال')
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'فرم قبل از خدمت'
        verbose_name_plural = 'فرم‌های قبل از خدمت'
