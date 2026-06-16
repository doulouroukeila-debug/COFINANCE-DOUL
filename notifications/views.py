from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Notification
from .serializers import NotificationSerializer


class NotificationListView(generics.ListAPIView):
    serializer_class = NotificationSerializer

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)

    def list(self, request, *args, **kwargs):
        qs = self.get_queryset()
        unread_type = request.query_params.get("unread")
        if unread_type and unread_type.lower() in ("true", "1"):
            qs = qs.filter(is_read=False)
        page = self.paginate_queryset(qs)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response({
                "notifications": serializer.data,
                "unread_count": self.get_queryset().filter(is_read=False).count(),
            })
        serializer = self.get_serializer(qs, many=True)
        return Response({
            "notifications": serializer.data,
            "unread_count": self.get_queryset().filter(is_read=False).count(),
        })


class MarkAsReadView(APIView):
    @extend_schema(responses=NotificationSerializer)
    def post(self, request, pk=None):
        if pk:
            notification = Notification.objects.get(id=pk, recipient=request.user)
            notification.is_read = True
            notification.save()
            return Response(NotificationSerializer(notification).data)
        Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
        return Response({"detail": "Toutes les notifications ont été marquées comme lues."})


class UnreadCountView(APIView):
    @extend_schema(responses={200: {"type": "object", "properties": {"unread_count": {"type": "integer"}}}})
    def get(self, request):
        count = Notification.objects.filter(recipient=request.user, is_read=False).count()
        return Response({"unread_count": count})
