from django.db import models
from django.conf import settings
from credits.models import CreditRequest


class Payment(models.Model):
    credit_request = models.ForeignKey(
        CreditRequest, on_delete=models.CASCADE, related_name="payments"
    )
    agent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="registered_payments",
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    payment_date = models.DateField()
    payment_method = models.CharField(
        max_length=20,
        choices=[
            ("CASH", "Espèces"),
            ("OM", "Orange Money"),
            ("WAVE", "Wave"),
            ("MTN", "MTN MoMo"),
        ],
    )
    reference = models.CharField(max_length=100, blank=True)
    is_late = models.BooleanField(default=False)
    late_days = models.IntegerField(default=0)
    penalty_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-payment_date"]

    def __str__(self):
        return f"Paiement {self.id} - {self.credit_request.id} - {self.amount} FCFA"

    def save(self, *args, **kwargs):
        from datetime import date
        if self.payment_date:
            latest_schedule = self.credit_request.schedules.filter(is_paid=False).first()
            if latest_schedule and self.payment_date > latest_schedule.due_date:
                self.is_late = True
                self.late_days = (self.payment_date - latest_schedule.due_date).days
                self.penalty_amount = self.amount * (self.late_days * 0.001)
        super().save(*args, **kwargs)
