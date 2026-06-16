from datetime import date, timedelta
from decimal import Decimal

from django.db import transaction
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import status, generics, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet

from accounts.permissions import IsClient, IsAgentOrAdmin
from notifications.models import Notification
from .models import CreditRequest, RepaymentSchedule
from .serializers import (
    CreditRequestListSerializer,
    CreditRequestDetailSerializer,
    CreditRequestCreateSerializer,
    CreditRequestStatusSerializer,
    RepaymentScheduleSerializer,
)


@extend_schema_view(
    retrieve=extend_schema(responses=CreditRequestDetailSerializer),
    update_status=extend_schema(request=CreditRequestStatusSerializer, responses=CreditRequestDetailSerializer),
)
class CreditRequestViewSet(ModelViewSet):
    def get_serializer_class(self):
        if self.action == "create":
            return CreditRequestCreateSerializer
        if self.action in ("retrieve", "update", "partial_update"):
            return CreditRequestDetailSerializer
        return CreditRequestListSerializer

    def get_queryset(self):
        user = self.request.user
        qs = CreditRequest.objects.all()
        if user.role == "CLIENT":
            qs = qs.filter(client=user)
        elif user.role == "AGENT":
            qs = qs.filter(agent=user) | qs.filter(agent__isnull=True)
        status_param = self.request.query_params.get("status")
        if status_param:
            qs = qs.filter(status=status_param)
        return qs

    def perform_create(self, serializer):
        credit = serializer.save(client=self.request.user)
        Notification.objects.create(
            recipient=self.request.user,
            title="Demande de cr\u00e9dit soumise",
            message=f"Votre demande de cr\u00e9dit #{credit.id} de {credit.amount} FCFA a \u00e9t\u00e9 soumise avec succ\u00e8s.",
            type="CREDIT_UPDATE",
        )

    @action(detail=True, methods=["post"])
    def update_status(self, request, pk=None):
        credit = self.get_object()
        serializer = CreditRequestStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        new_status = serializer.validated_data["status"]

        if credit.status == CreditRequest.Status.DISBURSED:
            return Response({"detail": "Le crédit est déjà décaissé."}, status=status.HTTP_400_BAD_REQUEST)
        if credit.status == CreditRequest.Status.REJECTED:
            return Response({"detail": "Le crédit a déjà été rejeté."}, status=status.HTTP_400_BAD_REQUEST)

        credit.status = new_status
        credit.agent = request.user
        credit.save()

        if new_status == CreditRequest.Status.APPROVED:
            self._generate_schedule(credit)

        Notification.objects.create(
            recipient=credit.client,
            title="Mise à jour de votre demande de crédit",
            message=f"Votre demande de crédit #{credit.id} est maintenant {credit.get_status_display()}.",
            type="CREDIT_UPDATE",
        )

        return Response(CreditRequestDetailSerializer(credit).data)

    def _generate_schedule(self, credit):
        RepaymentSchedule.objects.filter(credit_request=credit).delete()
        annual_rate = Decimal("0.12")
        monthly_rate = annual_rate / Decimal("12")
        total_interest = credit.amount * monthly_rate * credit.duration_months
        total_to_pay = credit.amount + total_interest
        monthly_payment = total_to_pay / credit.duration_months

        schedules = []
        for i in range(credit.duration_months):
            due = date.today() + timedelta(days=30 * (i + 1))
            principal_part = credit.amount / credit.duration_months
            interest_part = monthly_payment - principal_part
            schedules.append(RepaymentSchedule(
                credit_request=credit,
                installment_number=i + 1,
                due_date=due,
                principal_amount=principal_part,
                interest_amount=interest_part,
                total_amount=monthly_payment,
            ))
        RepaymentSchedule.objects.bulk_create(schedules)
