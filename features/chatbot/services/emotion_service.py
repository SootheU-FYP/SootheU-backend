# features/chatbot/services/emotion_service.py

from collections import defaultdict

from django.conf import settings
from huggingface_hub import InferenceClient
from django.core.exceptions import ValidationError

from features.mood_trackers.models import EmotionRecord
from features.mood_trackers.services import EMOTION_TO_BUCKET


class EmotionService:
    HF_MODEL = "AnasAlokla/multilingual_go_emotions"

    @staticmethod
    def detect(message_text: str) -> dict:
        try:
            client = InferenceClient(
                provider="hf-inference",
                api_key=settings.HUGGINGFACE_API_TOKEN,
            )

            result = client.text_classification(
                message_text,
                model=EmotionService.HF_MODEL,
            )

            if not result:
                return EmotionService._fallback()

            # `result` is a list of objects with label/score
            normalized = {}
            for item in result:
                label = EmotionService._normalize_label(item.label)
                normalized[label] = float(item.score)

            top_emotion = max(normalized, key=normalized.get)
            top_score = normalized[top_emotion]

            mood_bucket = EMOTION_TO_BUCKET.get(
                top_emotion,
                EmotionRecord.MoodBucket.OKAY,
            )

            return {
                "detected_emotion": top_emotion,
                "mood_bucket": mood_bucket,
                "confidence_score": round(top_score, 4),
                "intensity": EmotionService._calculate_intensity(top_score),
                "emotion_scores": normalized,
            }

        except Exception as exc:
            # Keep the chatbot alive even if HF is down
            return EmotionService._fallback(error=str(exc))

    @staticmethod
    def _normalize_label(label: str) -> str:
        # maps sadness -> Sadness, fear -> Fear, etc.
        if not label:
            return "Neutral"
        return label.strip().title()

    @staticmethod
    def _calculate_intensity(score: float) -> int:
        if score >= 0.90:
            return 5
        if score >= 0.75:
            return 4
        if score >= 0.60:
            return 3
        if score >= 0.40:
            return 2
        return 1

    @staticmethod
    def _fallback(error: str | None = None):
        return {
            "detected_emotion": EmotionRecord.EmotionType.Neutral,
            "mood_bucket": EmotionRecord.MoodBucket.OKAY,
            "confidence_score": 0,
            "intensity": 1,
            "emotion_scores": {},
            "error": error,
        }