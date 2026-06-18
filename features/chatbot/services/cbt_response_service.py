import logging
from .ml_model import generate_cbt_response

logger = logging.getLogger(__name__)


class CBTResponseService:

    @staticmethod
    def _fallback_response(message_text: str, detected_emotion: str) -> str:
        """
        Safe rule-based backup if model fails.
        """
        if detected_emotion == "sadness":
            return (
                "I hear that you're feeling really low right now. "
                "Would it help to talk about what’s weighing on you?"
            )

        if detected_emotion == "fear":
            return (
                "That sounds worrying. You're not alone in this. "
                "What feels most uncertain right now?"
            )

        if detected_emotion == "anger":
            return (
                "It sounds like something really frustrated you. "
                "Do you want to talk about what triggered it?"
            )

        return (
            "Thank you for sharing that with me. "
            "Can you tell me a bit more about what you're experiencing?"
        )

    @staticmethod
    def generate(
        *,
        message_text: str,
        detected_emotion: str,
        mood_bucket: str,
        crisis_detected: bool
    ) -> str:

        # 🚨 CRISIS HANDLING (ALWAYS FIRST)
        if crisis_detected:
            return (
                "I’m really glad you told me this. "
                "Your safety matters. Please reach out to a trusted person or local emergency support right now."
            )

        # 🤖 TRY MODEL FIRST
        try:
            response = generate_cbt_response(
                message_text=message_text,
                emotion=detected_emotion,
                mood_bucket=mood_bucket
            )

            # Safety check: if model returns empty/garbage
            if not response or len(response.strip()) < 10:
                raise ValueError("Empty or invalid model response")

            return response.strip()

        except Exception as e:
            # ⚠️ LOG ERROR FOR DEBUGGING
            logger.error(f"CBT model failed: {str(e)}")

            # 🧠 FALLBACK SYSTEM
            return CBTResponseService._fallback_response(
                message_text,
                detected_emotion
            )