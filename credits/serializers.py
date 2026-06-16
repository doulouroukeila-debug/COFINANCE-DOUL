from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field
from .models import CreditRequest, RepaymentSchedule


class RepaymentScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = RepaymentSchedule
        fields = "__all__"
        read_only_fields = ["id", "credit_request"]


class CreditRequestListSerializer(serializers.ModelSerializer):
    client_name = serializers.SerializerMethodField()

    class Meta:
        model = CreditRequest
        fields = [
            "id", "client", "client_name", "agent", "amount", "purpose",
            "duration_months", "status", "eligibility_score",
            "monthly_income", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "client", "eligibility_score", "created_at", "updated_at"]

    @extend_schema_field(str)
    def get_client_name(self, obj):
        return obj.client.get_full_name() or obj.client.username


class CreditRequestDetailSerializer(serializers.ModelSerializer):
    schedules = RepaymentScheduleSerializer(many=True, read_only=True)

    class Meta:
        model = CreditRequest
        fields = "__all__"
        read_only_fields = ["id", "client", "eligibility_score", "created_at", "updated_at"]


class CreditRequestCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CreditRequest
        fields = [
            "id", "amount", "purpose", "duration_months", "monthly_income", "documents", "eligibility_score",
        ]
        read_only_fields = ["id", "eligibility_score"]

    def create(self, validated_data):
        validated_data["client"] = self.context["request"].user
        return super().create(validated_data)


class CreditRequestStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=CreditRequest.Status.choices)
    agent_note = serializers.CharField(required=False, allow_blank=True)
