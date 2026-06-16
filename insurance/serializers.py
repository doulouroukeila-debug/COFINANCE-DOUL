from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field
from .models import InsuranceProduct, Subscription


class InsuranceProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = InsuranceProduct
        fields = "__all__"
        read_only_fields = ["id", "created_at"]


class SubscriptionSerializer(serializers.ModelSerializer):
    product_name = serializers.SerializerMethodField()
    days_until_expiry = serializers.SerializerMethodField()

    class Meta:
        model = Subscription
        fields = [
            "id", "product", "product_name", "client",
            "start_date", "end_date", "is_active",
            "days_until_expiry", "created_at",
        ]
        read_only_fields = ["id", "client", "end_date", "created_at"]

    @extend_schema_field(str)
    def get_product_name(self, obj):
        return obj.product.name

    @extend_schema_field(int)
    def get_days_until_expiry(self, obj):
        return obj.days_until_expiry()


class SubscriptionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subscription
        fields = ["product", "start_date"]
        extra_kwargs = {"start_date": {"required": False}}

    def create(self, validated_data):
        validated_data["client"] = self.context["request"].user
        product = validated_data["product"]
        from datetime import date, timedelta
        start = validated_data.get("start_date", date.today())
        validated_data["start_date"] = start
        validated_data["end_date"] = start + timedelta(days=30 * product.duration_months)
        return super().create(validated_data)
