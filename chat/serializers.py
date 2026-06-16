from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field
from .models import Conversation, Message


class MessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.SerializerMethodField()

    class Meta:
        model = Message
        fields = [
            "id", "conversation", "sender", "sender_name",
            "content", "is_read", "created_at",
        ]
        read_only_fields = ["id", "sender", "is_read", "created_at"]

    @extend_schema_field(str)
    def get_sender_name(self, obj):
        return obj.sender.get_full_name() or obj.sender.username


class MessageCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ["conversation", "content"]

    def create(self, validated_data):
        validated_data["sender"] = self.context["request"].user
        return super().create(validated_data)


class ConversationListSerializer(serializers.ModelSerializer):
    client_name = serializers.SerializerMethodField()
    agent_name = serializers.SerializerMethodField()
    last_message = serializers.SerializerMethodField()
    unread_count = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = [
            "id", "client", "client_name", "agent", "agent_name",
            "subject", "status", "last_message", "unread_count",
            "created_at", "updated_at",
        ]

    @extend_schema_field(str)
    def get_client_name(self, obj):
        return obj.client.get_full_name() or obj.client.username

    @extend_schema_field(str)
    def get_agent_name(self, obj):
        if obj.agent:
            return obj.agent.get_full_name() or obj.agent.username
        return None

    @extend_schema_field(dict)
    def get_last_message(self, obj):
        msg = obj.messages.last()
        if msg:
            return {
                "content": msg.content[:100],
                "sender_name": msg.sender.get_full_name() or msg.sender.username,
                "created_at": msg.created_at.isoformat(),
            }
        return None

    @extend_schema_field(int)
    def get_unread_count(self, obj):
        user = self.context["request"].user
        return obj.messages.filter(is_read=False).exclude(sender=user).count()


class ConversationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Conversation
        fields = ["id", "subject"]
        read_only_fields = ["id"]

    def create(self, validated_data):
        validated_data["client"] = self.context["request"].user
        return super().create(validated_data)


class ConversationAssignSerializer(serializers.Serializer):
    agent_id = serializers.IntegerField(required=False)
