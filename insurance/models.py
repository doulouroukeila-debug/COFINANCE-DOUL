from django.db import models
from django.conf import settings
from datetime import date, timedelta


class InsuranceProduct(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField()
    monthly_premium = models.DecimalField(max_digits=10, decimal_places=2)
    coverage_amount = models.DecimalField(max_digits=14, decimal_places=2)
    duration_months = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} - {self.monthly_premium} FCFA/mois"


class Subscription(models.Model):
    product = models.ForeignKey(
        InsuranceProduct, on_delete=models.CASCADE, related_name="subscriptions"
    )
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="insurance_subscriptions",
    )
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-start_date"]

    def __str__(self):
        return f"{self.client.get_full_name()} - {self.product.name}"

    def save(self, *args, **kwargs):
        if not self.end_date:
            self.end_date = self.start_date + timedelta(days=30 * self.product.duration_months)
        super().save(*args, **kwargs)

    def days_until_expiry(self):
        if not self.is_active:
            return -1
        delta = self.end_date - date.today()
        return delta.days
