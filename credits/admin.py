from django.contrib import admin
from .models import CreditRequest, RepaymentSchedule


class RepaymentScheduleInline(admin.TabularInline):
    model = RepaymentSchedule
    extra = 0


@admin.register(CreditRequest)
class CreditRequestAdmin(admin.ModelAdmin):
    list_display = ["id", "client", "amount", "status", "eligibility_score", "created_at"]
    list_filter = ["status"]
    inlines = [RepaymentScheduleInline]
