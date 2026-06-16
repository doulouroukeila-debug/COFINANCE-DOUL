from drf_spectacular.utils import extend_schema
from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsClient, IsAgentOrAdmin
from notifications.models import Notification
from .models import Conversation, Message
from .serializers import (
    ConversationListSerializer,
    ConversationCreateSerializer,
    ConversationAssignSerializer,
    MessageSerializer,
    MessageCreateSerializer,
)


class ConversationListCreateView(generics.ListCreateAPIView):
    def get_serializer_class(self):
        if self.request.method == "POST":
            return ConversationCreateSerializer
        return ConversationListSerializer

    def get_queryset(self):
        user = self.request.user
        qs = Conversation.objects.all()
        if user.role == "CLIENT":
            qs = qs.filter(client=user)
        status_param = self.request.query_params.get("status")
        if status_param:
            qs = qs.filter(status=status_param)
        return qs

    def perform_create(self, serializer):
        serializer.save(client=self.request.user)


class ConversationDetailView(generics.RetrieveAPIView):
    queryset = Conversation.objects.all()
    serializer_class = ConversationListSerializer


class ConversationAssignView(APIView):
    @extend_schema(request=ConversationAssignSerializer, responses=ConversationListSerializer)
    def post(self, request, pk):
        conversation = Conversation.objects.get(pk=pk)
        serializer = ConversationAssignSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        agent_id = serializer.validated_data.get("agent_id")
        if agent_id:
            from django.contrib.auth import get_user_model
            User = get_user_model()
            agent = User.objects.get(id=agent_id, role__in=["AGENT", "ADMIN"])
            conversation.agent = agent
        else:
            conversation.agent = request.user

        conversation.status = Conversation.Status.IN_PROGRESS
        conversation.save()

        Notification.objects.create(
            recipient=conversation.client,
            title="Conversation assignée",
            message=f"Un agent ({conversation.agent.get_full_name() or conversation.agent.username}) a pris en charge votre demande.",
            type="CHAT",
        )

        return Response(ConversationListSerializer(conversation, context={"request": request}).data)


class ConversationCloseView(APIView):
    @extend_schema(responses=ConversationListSerializer)
    def post(self, request, pk):
        conversation = Conversation.objects.get(pk=pk)
        conversation.status = Conversation.Status.CLOSED
        conversation.save()

        Notification.objects.create(
            recipient=conversation.client,
            title="Conversation fermée",
            message="Votre conversation de support a été fermée.",
            type="CHAT",
        )

        return Response(ConversationListSerializer(conversation, context={"request": request}).data)


class MessageListCreateView(generics.ListCreateAPIView):
    def get_serializer_class(self):
        if self.request.method == "POST":
            return MessageCreateSerializer
        return MessageSerializer

    def get_queryset(self):
        conversation_id = self.request.query_params.get("conversation")
        qs = Message.objects.all()
        if conversation_id:
            qs = qs.filter(conversation_id=conversation_id)
        return qs

    def perform_create(self, serializer):
        msg = serializer.save(sender=self.request.user)
        msg.conversation.messages.filter(is_read=False).exclude(sender=self.request.user).update(is_read=True)


class MarkMessagesReadView(APIView):
    @extend_schema(responses={200: {"type": "object", "properties": {"detail": {"type": "string"}}}})
    def post(self, request, conversation_id):
        Message.objects.filter(
            conversation_id=conversation_id,
            is_read=False,
        ).exclude(sender=request.user).update(is_read=True)
        return Response({"detail": "Messages marqués comme lus."})
