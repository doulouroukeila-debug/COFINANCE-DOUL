from django.db import transaction
from rest_framework import status, generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsClient, IsAgentOrAdmin
from notifications.models import Notification
from credits.models import CreditRequest
from .models import Payment
from .serializers import PaymentSerializer, PaymentCreateSerializer


class PaymentListCreateView(generics.ListCreateAPIView):
    def get_serializer_class(self):
        if self.request.method == "POST":
            return PaymentCreateSerializer
        return PaymentSerializer

    def get_queryset(self):
        user = self.request.user
        qs = Payment.objects.all()
        if user.role == "CLIENT":
            qs = qs.filter(credit_request__client=user)
        credit_id = self.request.query_params.get("credit_request")
        if credit_id:
            qs = qs.filter(credit_request_id=credit_id)
        return qs

    def perform_create(self, serializer):
        payment = serializer.save(agent=self.request.user)

        schedule = payment.credit_request.schedules.filter(is_paid=False).first()
        if schedule:
            schedule.is_paid = True
            schedule.save()
            remaining = payment.credit_request.schedules.filter(is_paid=False).first()
            if not remaining:
                credit = payment.credit_request
                credit.status = CreditRequest.Status.DISBURSED
                credit.save()

        Notification.objects.create(
            recipient=payment.credit_request.client,
            title="Remboursement enregistré",
            message=f"Un paiement de {payment.amount} FCFA a été enregistré sur votre crédit #{payment.credit_request.id}.",
            type="PAYMENT",
        )


class PaymentDetailView(generics.RetrieveAPIView):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer


class PaymentHistoryView(generics.ListAPIView):
    serializer_class = PaymentSerializer

    def get_queryset(self):
        return Payment.objects.filter(credit_request__client=self.request.user)
