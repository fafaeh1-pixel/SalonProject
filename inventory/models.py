from django.db import models


class ProductCategory(models.Model):
    name = models.CharField(max_length=100, verbose_name='نام دسته')

    class Meta:
        verbose_name = 'دسته محصول'
        verbose_name_plural = 'دسته‌های محصول'

    def __str__(self):
        return self.name


class Product(models.Model):
    """موجودی محصولات"""
    category = models.ForeignKey(ProductCategory, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=200, verbose_name='نام محصول')
    brand = models.CharField(max_length=100, blank=True, verbose_name='برند')
    unit = models.CharField(max_length=50, default='عدد', verbose_name='واحد')
    quantity = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='موجودی')
    min_quantity = models.DecimalField(max_digits=10, decimal_places=2, default=5, verbose_name='حداقل موجودی')
    price_per_unit = models.DecimalField(max_digits=10, decimal_places=0, default=0, verbose_name='قیمت هر واحد')
    supplier = models.CharField(max_length=200, blank=True, verbose_name='تأمین‌کننده')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'محصول'
        verbose_name_plural = 'محصولات'

    def __str__(self):
        return f"{self.name} ({self.quantity} {self.unit})"

    @property
    def is_low_stock(self):
        return self.quantity <= self.min_quantity


class StockTransaction(models.Model):
    """تراکنش‌های انبار"""
    TRANSACTION_TYPES = (
        ('in', 'ورود'),
        ('out', 'خروج'),
        ('adjust', 'تعدیل'),
    )
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='transactions')
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPES)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'تراکنش انبار'
        verbose_name_plural = 'تراکنش‌های انبار'
