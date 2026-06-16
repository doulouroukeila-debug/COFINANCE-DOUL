from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field
from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    client_name = serializers.SerializerMethodField()

    class Meta:
        model = Payment
        fields = [
            "id", "credit_request", "client_name", "agent", "amount",
            "payment_date", "payment_method", "reference",
            "is_late", "late_days", "penalty_amount", "created_at",
        ]
        read_only_fields = ["id", "is_late", "late_days", "penalty_amount", "created_at"]

    @extend_schema_field(str)
    def get_client_name(self, obj):
        return obj.credit_request.client.get_full_name() or obj.credit_request.client.username


class PaymentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            "credit_request", "amount", "payment_date",
            "payment_method", "reference",
        ]
        extra_kwargs = {"payment_date": {"required": False}}
