from django.db import models


class ServiceCategory(models.Model):
    """دسته‌بندی خدمات"""
    name = models.CharField(max_length=100, verbose_name='نام دسته')
    icon = models.CharField(max_length=50, blank=True, verbose_name='آیکون')
    description = models.TextField(blank=True, verbose_name='توضیحات')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    order = models.PositiveIntegerField(default=0, verbose_name='ترتیب نمایش')

    class Meta:
        verbose_name = 'دسته‌بندی خدمات'
        verbose_name_plural = 'دسته‌بندی‌های خدمات'
        ordering = ['order', 'name']

    def __str__(self):
        return self.name


class Service(models.Model):
    """خدمات آرایشگاه"""
    category = models.ForeignKey(ServiceCategory, on_delete=models.CASCADE, related_name='services', verbose_name='دسته‌بندی')
    name = models.CharField(max_length=200, verbose_name='نام خدمت')
    description = models.TextField(blank=True, verbose_name='توضیحات')
    duration = models.PositiveIntegerField(verbose_name='مدت زمان (دقیقه)')
    price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name='قیمت (تومان)')
    discount_price = models.DecimalField(max_digits=10, decimal_places=0, null=True, blank=True, verbose_name='قیمت تخفیف‌دار')
    image = models.ImageField(upload_to='services/', blank=True, null=True, verbose_name='تصویر')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    is_featured = models.BooleanField(default=False, verbose_name='ویژه')
    loyalty_points = models.PositiveIntegerField(default=10, verbose_name='امتیاز وفاداری')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'خدمت'
        verbose_name_plural = 'خدمات'
        ordering = ['category', 'name']

    def __str__(self):
        return f"{self.name} - {self.price:,} تومان"

    @property
    def final_price(self):
        return self.discount_price if self.discount_price else self.price

    @property
    def has_discount(self):
        return self.discount_price and self.discount_price < self.price
