from datetime import date, timedelta

from django.db.models import Count, Sum, Q
from django.db.models.functions import TruncDate
from drf_spectacular.utils import extend_schema
from rest_framework.views import APIView
from rest_framework.response import Response
from accounts.permissions import IsAgentOrAdmin

from credits.models import CreditRequest
from repayments.models import Payment
from insurance.models import Subscription
from chat.models import Conversation


class AdminDashboardView(APIView):
    permission_classes = [IsAgentOrAdmin]

    @extend_schema(responses={200: {"type": "object"}})
    def get(self, request):
        days = int(request.query_params.get("days", 30))
        since = date.today() - timedelta(days=days)

        credits = CreditRequest.objects.filter(created_at__date__gte=since)
        payments = Payment.objects.filter(payment_date__gte=since)
        subscriptions = Subscription.objects.filter(created_at__date__gte=since)
        conversations = Conversation.objects.filter(created_at__date__gte=since)

        total_collected = payments.aggregate(total=Sum("amount"))["total"] or 0
        total_requested = credits.aggregate(total=Sum("amount"))["total"] or 0

        data = {
            "credits": {
                "total": credits.count(),
                "by_status": credits.values("status").annotate(count=Count("id")),
                "total_amount_requested": total_requested,
            },
            "recovery": {
                "total_collected": total_collected,
                "total_payments": payments.count(),
                "recovery_rate": round(
                    (total_collected / total_requested * 100) if total_requested > 0 else 0, 2
                ),
            },
            "insurance": {
                "active_subscriptions": subscriptions.filter(is_active=True).count(),
                "total_subscriptions": subscriptions.count(),
            },
            "support": {
                "open_conversations": conversations.filter(
                    status__in=[Conversation.Status.OPEN, Conversation.Status.IN_PROGRESS]
                ).count(),
                "total_conversations": conversations.count(),
                "by_status": conversations.values("status").annotate(count=Count("id")),
            },
            "period": {"days": days, "since": since.isoformat()},
        }

        agent_param = request.query_params.get("agent")
        if agent_param:
            data["credits"]["by_status"] = credits.filter(agent_id=agent_param).values("status").annotate(
                count=Count("id")
            )

        region_param = request.query_params.get("region")
        if region_param:
            from accounts.models import User
            users_in_region = User.objects.filter(region=region_param)
            data["credits"]["by_status"] = credits.filter(client__in=users_in_region).values(
                "status"
            ).annotate(count=Count("id"))

        return Response(data)
