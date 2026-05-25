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
            trunc = TruncDay
        elif period == "yearly":
            start = now - timedelta(days=365)
            trunc = TruncMonth
        else:
            raise ValidationError({"period": "period must be weekly, monthly, or yearly."})

        return start, now, trunc
    
    # --------------- Add Emotion Record ------------------
    @staticmethod
    def create_record(*, client, data: dict) -> EmotionRecord:
        emotion = data.get("emotion")
        intensity = data.get("intensity", 3)
        source = data.get("source", EmotionRecord.Source.MANUAL)
        note = data.get("note")
        detected_at = data.get("detected_at")
        if not detected_at:
            detected_at = timezone.now()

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
            detected_at=detected_at,
        )
    
    # --------------- Get Mood count over a specific period ------------------
    @staticmethod
    def get_mood_counts(*, client, period: str, group_by: str = "bucket"):
        start, end, _ = EmotionService._get_window(period)

        if group_by not in {"bucket", "emotion"}:
            raise ValidationError({"group_by": "group_by must be bucket or emotion."})

        field = "mood_bucket" if group_by == "bucket" else "emotion"

        qs = EmotionRecord.objects.filter(
            client=client,
            detected_at__gte=start,
            detected_at__lte=end,
        )

        rows = (
            qs.values(field)
            .annotate(count=Count("id"))
            .order_by()
        )

        items = []
        for row in rows:
            key = row[field]
            label = MOOD_BUCKET_LABELS.get(key, EMOTION_LABELS.get(key, key))
            items.append({
                "key": key,
                "label": label,
                "count": row["count"],
            })

        return {
            "period": period,
            "group_by": group_by,
            "total": qs.count(),
            "items": items,
        }
    
    # --------------- Get Mood chart over a specific period ------------------
    @staticmethod
    def get_mood_chart(*, client, period: str):
        start, end, trunc_func = EmotionService._get_window(period)

        bucket_score_case = Case(
            When(mood_bucket=EmotionRecord.MoodBucket.GREAT, then=Value(5)),
            When(mood_bucket=EmotionRecord.MoodBucket.GOOD, then=Value(4)),
            When(mood_bucket=EmotionRecord.MoodBucket.OKAY, then=Value(3)),
            When(mood_bucket=EmotionRecord.MoodBucket.NOT_GOOD, then=Value(2)),
            When(mood_bucket=EmotionRecord.MoodBucket.BAD, then=Value(1)),
            output_field=IntegerField(),
        )

        weighted_score_expr = ExpressionWrapper(
            bucket_score_case * F("intensity"),
            output_field=FloatField(),
        )

        qs = (
            EmotionRecord.objects.filter(
                client=client,
                detected_at__gte=start,
                detected_at__lte=end,
            )
            .annotate(period_start=trunc_func("detected_at"))
            .annotate(bucket_score=bucket_score_case)
            .annotate(weighted_score=weighted_score_expr)
            .values("period_start")
            .annotate(
                count=Count("id"),
                total_weighted_score=Sum("weighted_score"),
                total_intensity=Sum("intensity"),
            )
            .order_by("period_start")
        )

        points = []
        for row in qs:
            total_intensity = row["total_intensity"] or 1
            avg_score = float(row["total_weighted_score"] or 0) / float(total_intensity)

            period_start = row["period_start"]
            if period == "weekly":
                label = period_start.strftime("%a")
            elif period == "monthly":
                label = period_start.strftime("%d")
            else:
                label = period_start.strftime("%b")

            points.append({
                "label": label,
                "score": round(avg_score, 2),
                "count": row["count"],
            })

        return {
            "period": period,
            "points": points,
        }
    

    #--------------- Insight on User mood -----------
    @staticmethod
    def _validate_emotion(emotion):
        valid_emotions = [choice[0] for choice in EmotionRecord.EmotionType.choices]
        if emotion not in valid_emotions:
            raise ValidationError("Invalid emotion provided")

    @staticmethod
    def _apply_period_filter(queryset, period):
        now = timezone.now()

        if period == "weekly":
            return queryset.filter(detected_at__gte=now - timedelta(days=7))
        elif period == "monthly":
            return queryset.filter(detected_at__gte=now - timedelta(days=30))
        elif period == "yearly":
            return queryset.filter(detected_at__gte=now - timedelta(days=365))

        return queryset

    @staticmethod
    def get_notes_queryset(client, emotion, period=None):
        EmotionService._validate_emotion(emotion)

        queryset = EmotionRecord.objects.filter(
            client=client,
            emotion=emotion,
        ).exclude(note__isnull=True).exclude(note__exact="")

        queryset = EmotionService._apply_period_filter(queryset, period)

        return queryset.order_by("-detected_at")