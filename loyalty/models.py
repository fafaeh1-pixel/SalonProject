from django.db import models
from accounts.models import User


class LoyaltyTransaction(models.Model):
    """تراکنش‌های امتیاز وفاداری"""
    TYPES = (
        ('earn', 'کسب امتیاز'),
        ('redeem', 'استفاده از امتیاز'),
        ('expire', 'منقضی شده'),
        ('bonus', 'امتیاز جایزه'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='loyalty_transactions')
    transaction_type = models.CharField(max_length=10, choices=TYPES)
    points = models.IntegerField(verbose_name='امتیاز')
    description = models.CharField(max_length=200, verbose_name='توضیح')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'تراکنش امتیاز'
        verbose_name_plural = 'تراکنش‌های امتیاز'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user} - {self.points} امتیاز"


class Campaign(models.Model):
    """کمپین‌های تخفیف"""
    name = models.CharField(max_length=200, verbose_name='نام کمپین')
    description = models.TextField(blank=True, verbose_name='توضیحات')
    discount_type = models.CharField(
        max_length=20,
        choices=[('percent', 'درصدی'), ('fixed', 'مبلغ ثابت')],
        default='percent',
        verbose_name='نوع تخفیف'
    )
    discount_value = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='مقدار تخفیف')
    code = models.CharField(max_length=50, unique=True, verbose_name='کد تخفیف')
    max_uses = models.PositiveIntegerField(default=100, verbose_name='حداکثر استفاده')
    used_count = models.PositiveIntegerField(default=0, verbose_name='تعداد استفاده')
    start_date = models.DateField(verbose_name='تاریخ شروع')
    end_date = models.DateField(verbose_name='تاریخ پایان')
    is_active = models.BooleanField(default=True, verbose_name='فعال')

    class Meta:
        verbose_name = 'کمپین'
        verbose_name_plural = 'کمپین‌ها'

    def __str__(self):
        return f"{self.name} ({self.code})"
