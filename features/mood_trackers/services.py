from datetime import timedelta
from django.db.models import Count, Sum, Value, IntegerField, FloatField, Case, When
from django.db.models.functions import TruncDay, TruncWeek, TruncMonth
from django.db.models.expressions import ExpressionWrapper, F
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .models import EmotionRecord


EMOTION_TO_BUCKET = {
    # GREAT
    "Admiration": EmotionRecord.MoodBucket.GREAT,
    "Love": EmotionRecord.MoodBucket.GREAT,
    "Amusement": EmotionRecord.MoodBucket.GREAT,
    "Optimism": EmotionRecord.MoodBucket.GREAT,
    "Approval": EmotionRecord.MoodBucket.GREAT,
    "Caring": EmotionRecord.MoodBucket.GREAT,
    "Relief": EmotionRecord.MoodBucket.GREAT,
    "Gratitude": EmotionRecord.MoodBucket.GREAT,
    "Excitement": EmotionRecord.MoodBucket.GREAT,
    "Joy": EmotionRecord.MoodBucket.GREAT,

    # GOOD
    "Pride": EmotionRecord.MoodBucket.GOOD,
    "Realization": EmotionRecord.MoodBucket.GOOD,
    "Curiosity": EmotionRecord.MoodBucket.GOOD,
    "Desire": EmotionRecord.MoodBucket.GOOD,
    "Surprise": EmotionRecord.MoodBucket.GOOD,

    # OKAY
    "Neutral": EmotionRecord.MoodBucket.OKAY,
    "Confusion": EmotionRecord.MoodBucket.OKAY,

    # NOT GOOD
    "Nervousness": EmotionRecord.MoodBucket.NOT_GOOD,
    "Annoyance": EmotionRecord.MoodBucket.NOT_GOOD,
    "Disappointment": EmotionRecord.MoodBucket.NOT_GOOD,
    "Disapproval": EmotionRecord.MoodBucket.NOT_GOOD,
    "Embarrassment": EmotionRecord.MoodBucket.NOT_GOOD,

    # BAD
    "Anger": EmotionRecord.MoodBucket.BAD,
    "Remorse": EmotionRecord.MoodBucket.BAD,
    "Sadness": EmotionRecord.MoodBucket.BAD,
    "Disgust": EmotionRecord.MoodBucket.BAD,
    "Grief": EmotionRecord.MoodBucket.BAD,
    "Fear": EmotionRecord.MoodBucket.BAD,
}

MOOD_BUCKET_SCORE = {
    EmotionRecord.MoodBucket.GREAT: 5,
    EmotionRecord.MoodBucket.GOOD: 4,
    EmotionRecord.MoodBucket.OKAY: 3,
    EmotionRecord.MoodBucket.NOT_GOOD: 2,
    EmotionRecord.MoodBucket.BAD: 1,
}

MOOD_BUCKET_LABELS = dict(EmotionRecord.MoodBucket.choices)
EMOTION_LABELS = dict(EmotionRecord.EmotionType.choices)


class EmotionService:
    @staticmethod
    def _get_window(period: str):
        now = timezone.now()

        if period == "weekly":
            start = now - timedelta(days=7)
            trunc = TruncDay
        elif period == "monthly":
            start = now - timedelta(days=30)
            trunc = TruncWeek
        elif period == "yearly":
            start = now - timedelta(days=365)
            trunc = TruncMonth
        else:
            raise ValidationError({"period": "period must be weekly, monthly, or yearly."})

        return start, now, trunc

    @staticmethod
    def create_record(*, client, data: dict) -> EmotionRecord:
        emotion = data.get("emotion")
        intensity = data.get("intensity", 3)
        source = data.get("source", EmotionRecord.Source.MANUAL)
        note = data.get("note")

        if emotion not in EMOTION_TO_BUCKET:
            raise ValidationError({"emotion": "Invalid emotion."})

        if intensity < 1 or intensity > 5:
            raise ValidationError({"intensity": "Intensity must be between 1 and 5."})

        valid_sources = [choice[0] for choice in EmotionRecord.Source.choices]
        if source not in valid_sources:
            raise ValidationError({"source": "Invalid source."})

        mood_bucket = EMOTION_TO_BUCKET[emotion]

        return EmotionRecord.objects.create(
            client=client,
            emotion=emotion,
            mood_bucket=mood_bucket,
            intensity=intensity,
            source=source,
            note=note,
        )
