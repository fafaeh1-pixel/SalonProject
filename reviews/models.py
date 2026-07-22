from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from accounts.models import User
from stylists.models import Stylist
from appointments.models import Appointment


class Review(models.Model):
    """نظرات و امتیازدهی"""
    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE, related_name='review')
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    stylist = models.ForeignKey(Stylist, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name='امتیاز'
    )
    comment = models.TextField(blank=True, verbose_name='نظر')
    is_approved = models.BooleanField(default=False, verbose_name='تأیید شده')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'نظر'
        verbose_name_plural = 'نظرات'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.customer} → {self.stylist} ({self.rating}⭐)"
