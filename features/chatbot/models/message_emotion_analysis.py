import uuid
from django.db import models
from features.chatbot.models.chat_message import ChatMessage

class MessageEmotionAnalysis(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    message = models.OneToOneField(
        ChatMessage,
        on_delete=models.CASCADE,
        related_name="emotion_analysis"
    )

    detected_emotion = models.CharField(
        max_length=50
    )

    mood_bucket = models.CharField(
        max_length=20
    )

    confidence_score = models.FloatField(
        null=True,
        blank=True
    )

    intensity = models.IntegerField(
        default=1
    )

    avatar_expression = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )

    crisis_detected = models.BooleanField(
        default=False
    )

    crisis_score = models.FloatField(
        default=0
    )

    analyzed_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.detected_emotion} ({self.confidence_score})"