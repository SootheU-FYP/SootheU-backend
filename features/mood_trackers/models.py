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

    class MoodBucket(models.TextChoices):
        GREAT = "great", "Great"
        GOOD = "good", "Good"
        OKAY = "okay", "Okay"
        NOT_GOOD = "not_good", "Not Good"
        BAD = "bad", "Bad"

    class Source(models.TextChoices):
        MANUAL = "manual", "Manual"
        AI = "ai", "AI"
    
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name="emotion_records")
    emotion = models.CharField(max_length=50, choices=EmotionType.choices)
    # map 28 emotions to 5 Mood buckets
    mood_bucket = models.CharField(max_length=20, choices=MoodBucket.choices, default=MoodBucket.OKAY)
    intensity = models.IntegerField(default=1)  # scale 1–5

    source = models.CharField(max_length=10, choices=Source.choices, default=Source.AI)

    note = models.TextField(blank=True, null=True)

    detected_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["client", "detected_at"]),
            models.Index(fields=["emotion"]),
        ]
    def __str__(self):
        return f"{self.client} - {self.emotion} @ {self.detected_at.isoformat()}"