from features.clients.models import Client
from django.db import models

class EmotionRecord(models.Model):
    class EmotionType(models.TextChoices):
        Admiration = 'Admiration', 'admiration'
        Love = 'Love', 'love'
        Amusement = 'Amusement', 'amusement'
        Nervousness = 'Nervousness', 'nervousness'
        Anger = 'Anger', 'anger'
        Optimism = 'Optimism', 'optimism'
        Annoyance = 'Annoyance', 'annoyance'
        Pride = 'Pride', 'pride'
        Approval = 'Approval', 'approval'
        Realization = 'Realization', 'realization'
        Caring = 'Caring', 'caring'
        Relief = 'Relief', 'relief'
        Confusion = 'Confusion', 'confusion'
        Remorse = 'Remorse', 'remorse'
        Curiosity = 'Curiosity', 'curiosity'
        Sadness = 'Sadness', 'sadness'
        Desire = 'Desire', 'desire'
        Surprise = 'Surprise', 'surprise'
        Disappointment = 'Disappointment', 'disappointment'
        Disapproval = 'Disapproval', 'disapproval'
        Disgust = 'Disgust', 'disgust'
        Gratitude = 'Gratitude', 'gratitude'
        Embarrassment = 'Embarrassment', 'embarrassment'
        Grief = 'Grief', 'grief'
        Excitement = 'Excitement', 'excitement'
        Joy = 'Joy', 'joy'
        Fear = 'Fear', 'fear'
        Neutral = 'Neutral', 'neutral'
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name="emotion_records")
    emotion = models.CharField(max_length=50, choices=EmotionType.choices)
    detected_at = models.DateTimeField(auto_now_add=True)
    # optional metadata such as source ('client' or 'chatbot'), confidence, message_id, model_version, etc.
    metadata = models.JSONField(null=True, blank=True, default=dict)

    class Meta:
        indexes = [
            models.Index(fields=["client", "detected_at"]),
            models.Index(fields=["emotion"]),
        ]
    def __str__(self):
        return f"{self.client} - {self.emotion} @ {self.detected_at.isoformat()}"