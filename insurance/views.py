from rest_framework import generics, permissions, status
from rest_framework.response import Response

from accounts.permissions import IsClient, IsAdmin, IsAgentOrAdmin
from notifications.models import Notification
from .models import InsuranceProduct, Subscription
from .serializers import (
    InsuranceProductSerializer,
    SubscriptionSerializer,
    SubscriptionCreateSerializer,
)


class InsuranceProductListView(generics.ListAPIView):
    queryset = InsuranceProduct.objects.filter(is_active=True)
    serializer_class = InsuranceProductSerializer
    permission_classes = [permissions.IsAuthenticated]


class InsuranceProductDetailView(generics.RetrieveAPIView):
    queryset = InsuranceProduct.objects.all()
    serializer_class = InsuranceProductSerializer
    permission_classes = [permissions.IsAuthenticated]


class InsuranceProductCreateView(generics.CreateAPIView):
    queryset = InsuranceProduct.objects.all()
    serializer_class = InsuranceProductSerializer
    permission_classes = [IsAdmin]


class SubscriptionListCreateView(generics.ListCreateAPIView):
    def get_serializer_class(self):
        if self.request.method == "POST":
            return SubscriptionCreateSerializer
        return SubscriptionSerializer

    def get_queryset(self):
        user = self.request.user
        qs = Subscription.objects.all()
        if user.role == "CLIENT":
            qs = qs.filter(client=user)
        return qs

    def perform_create(self, serializer):
        sub = serializer.save(client=self.request.user)
        Notification.objects.create(
            recipient=self.request.user,
            title="Souscription confirmée",
            message=f"Votre souscription {sub.product.name} est active. Couverture jusqu'au {sub.end_date}.",
            type="SUBSCRIPTION",
        )


class SubscriptionDetailView(generics.RetrieveAPIView):
    queryset = Subscription.objects.all()
    serializer_class = SubscriptionSerializer
    permission_classes = [permissions.IsAuthenticated]
