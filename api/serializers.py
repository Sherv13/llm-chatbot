# api/serializers.py
from rest_framework import serializers
from .models import Conversation, Message


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Message
        fields = ["id", "role", "content", "created_at"]


class ConversationSerializer(serializers.ModelSerializer):
    messages = MessageSerializer(many=True, read_only=True)
    message_count = serializers.SerializerMethodField()

    class Meta:
        model  = Conversation
        fields = ["id", "title", "created_at", "updated_at", "message_count", "messages"]

    def get_message_count(self, obj):
        return obj.messages.count()


class ConversationListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list views (no nested messages)."""
    message_count = serializers.SerializerMethodField()

    class Meta:
        model  = Conversation
        fields = ["id", "title", "created_at", "updated_at", "message_count"]

    def get_message_count(self, obj):
        return obj.messages.count()
