from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """مدل کاربر سفارشی با سه نقش"""
    ROLE_CHOICES = (
        ('admin', 'مدیر'),
        ('stylist', 'آرایشگر'),
        ('customer', 'مشتری'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='customer', verbose_name='نقش')
    phone = models.CharField(max_length=15, blank=True, null=True, verbose_name='شماره موبایل')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name='تصویر پروفایل')
    birth_date = models.DateField(blank=True, null=True, verbose_name='تاریخ تولد')
    address = models.TextField(blank=True, null=True, verbose_name='آدرس')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'کاربر'
        verbose_name_plural = 'کاربران'

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    @property
    def is_admin(self):
        return self.role == 'admin'

    @property
    def is_stylist(self):
        return self.role == 'stylist'

    @property
    def is_customer(self):
        return self.role == 'customer'


class CustomerProfile(models.Model):
    """پروفایل CRM مشتری"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='customer_profile')
    skin_type = models.CharField(max_length=50, blank=True, verbose_name='نوع پوست')
    hair_type = models.CharField(max_length=50, blank=True, verbose_name='نوع مو')
    allergies = models.TextField(blank=True, verbose_name='حساسیت‌ها')
    preferences = models.TextField(blank=True, verbose_name='ترجیحات')
    notes = models.TextField(blank=True, verbose_name='یادداشت')
    total_visits = models.PositiveIntegerField(default=0, verbose_name='تعداد مراجعات')
    total_spent = models.DecimalField(max_digits=12, decimal_places=0, default=0, verbose_name='مجموع پرداختی')
    loyalty_points = models.PositiveIntegerField(default=0, verbose_name='امتیاز وفاداری')

    class Meta:
        verbose_name = 'پروفایل مشتری'
        verbose_name_plural = 'پروفایل‌های مشتریان'

    def __str__(self):
        return f"پروفایل {self.user.get_full_name()}"
