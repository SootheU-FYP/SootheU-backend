from rest_framework import serializers
from features.chatbot.models.chat_session import ChatSession

class AnalyzeMessageSerializer(serializers.Serializer):
    session_id = serializers.UUIDField(required=False)
    message = serializers.CharField()

class GenerateResponseSerializer(serializers.Serializer):
    session_id = serializers.UUIDField()
    message_id = serializers.UUIDField()

class ChatSessionListSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatSession
        fields = [
            "id",
            "title",
            "latest_emotion",
            "last_message_at",
            "updated_at"
        ]