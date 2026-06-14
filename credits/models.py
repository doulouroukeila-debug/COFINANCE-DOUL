from django.db import models
from django.conf import settings
from decimal import Decimal


class CreditRequest(models.Model):
    class Status(models.TextChoices):
        SUBMITTED = "SUBMITTED", "Soumise"
        UNDER_REVIEW = "UNDER_REVIEW", "En analyse"
        APPROVED = "APPROVED", "Approuvée"
        DISBURSED = "DISBURSED", "Décaissée"
        REJECTED = "REJECTED", "Rejetée"

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="credit_requests",
    )
    agent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name="processed_credits",
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    purpose = models.TextField()
    duration_months = models.PositiveIntegerField()
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.SUBMITTED)
    eligibility_score = models.IntegerField(null=True, blank=True)
    monthly_income = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    documents = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Crédit {self.id} - {self.client.get_full_name()} - {self.amount} FCFA"

    def calculate_eligibility_score(self):
        score = 0
        if self.monthly_income:
            ratio = self.amount / self.monthly_income
            if ratio <= 3:
                score += 40
            elif ratio <= 5:
                score += 25
            else:
                score += 10
        score += 20
        previous_credits = CreditRequest.objects.filter(
            client=self.client, status=CreditRequest.Status.DISBURSED
        ).count()
        score += min(previous_credits * 10, 20)
        if self.duration_months <= 6:
            score += 10
        elif self.duration_months <= 12:
            score += 5
        if self.client.role == "CLIENT":
            score += 10
        return min(score, 100)

    def save(self, *args, **kwargs):
        if not self.eligibility_score:
            self.eligibility_score = self.calculate_eligibility_score()
        super().save(*args, **kwargs)


class RepaymentSchedule(models.Model):
    credit_request = models.ForeignKey(
        CreditRequest, on_delete=models.CASCADE, related_name="schedules"
    )
    installment_number = models.PositiveIntegerField()
    due_date = models.DateField()
    principal_amount = models.DecimalField(max_digits=12, decimal_places=2)
    interest_amount = models.DecimalField(max_digits=12, decimal_places=2)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    is_paid = models.BooleanField(default=False)

    class Meta:
        ordering = ["due_date"]
        unique_together = ["credit_request", "installment_number"]

    def __str__(self):
        return f"Échéance {self.installment_number} - {self.due_date} - {self.total_amount} FCFA"
