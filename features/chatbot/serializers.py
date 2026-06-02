from rest_framework import serializers
from features.chatbot.models.chat_session import ChatSession
from features.chatbot.models.chat_message import ChatMessage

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

class EmotionAnalysisSerializer(serializers.ModelSerializer):
    class Meta:
        from features.chatbot.models.message_emotion_analysis import MessageEmotionAnalysis

        model = MessageEmotionAnalysis
        fields = [
            "detected_emotion",
            "mood_bucket",
            "confidence_score",
            "intensity",
            "crisis_detected",
            "crisis_score",
            "emotion_scores",
        ]

class ChatMessageSerializer(serializers.ModelSerializer):
    emotion_analysis = EmotionAnalysisSerializer(read_only=True)

    class Meta:
        model = ChatMessage
        fields = [
            "id",
            "sender",
            "content",
            "created_at",
            "emotion_analysis"
        ]