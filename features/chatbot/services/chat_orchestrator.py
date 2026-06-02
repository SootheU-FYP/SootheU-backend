from django.db import transaction
from django.utils import timezone

from features.chatbot.models.chat_message import ChatMessage
from features.chatbot.models.message_emotion_analysis import MessageEmotionAnalysis
from features.mood_trackers.models import EmotionRecord
from features.mood_trackers.services import EmotionService as MoodTrackerService

from .emotion_service import EmotionService
from .crisis_service import CrisisService
from .chat_session_service import ChatSessionService
from .chat_message_service import ChatMessageService
from .cbt_response_service import CBTResponseService

class ChatOrchestrator:

    @staticmethod
    @transaction.atomic
    def analyze_message(*, client, message, session_id=None):
        session = ChatSessionService.get_or_create_session(client=client, session_id=session_id)

        client_message = ChatMessageService.create_client_message(session=session, content=message)

        emotion_result = EmotionService.detect(message)
        crisis_result = CrisisService.detect(message)

        analysis = MessageEmotionAnalysis.objects.create(
            message=client_message,
            detected_emotion=emotion_result["detected_emotion"],
            mood_bucket=emotion_result["mood_bucket"],
            confidence_score=emotion_result["confidence_score"],
            intensity=emotion_result["intensity"],
            emotion_scores=emotion_result["emotion_scores"],
            crisis_detected=crisis_result["crisis_detected"],
            crisis_score=crisis_result["crisis_score"],
        )

        MoodTrackerService.create_record(
            client=client,
            data={
                "emotion": emotion_result["detected_emotion"],
                "intensity": emotion_result["intensity"],
                "source": EmotionRecord.Source.AI,
                "note": message,
                "detected_at": timezone.now(),
            },
        )

        session.latest_emotion = emotion_result["detected_emotion"]
        session.last_message_at = timezone.now()
        session.save(update_fields=["latest_emotion", "last_message_at", "updated_at"])

        return {
            "session_id": str(session.id),
            "message_id": str(client_message.id),
            "analysis_id": str(analysis.id),
            "detected_emotion": emotion_result["detected_emotion"],
            "mood_bucket": emotion_result["mood_bucket"],
            "intensity": emotion_result["intensity"],
            "confidence_score": emotion_result["confidence_score"],
            "emotion_scores": emotion_result["emotion_scores"],
            "crisis_detected": crisis_result["crisis_detected"],
            "crisis_score": crisis_result["crisis_score"],
        }
    
    @staticmethod
    @transaction.atomic
    def generate_response(*, client, session_id, message_id):
        session = ChatSessionService.get_or_create_session(client=client, session_id=session_id)

        client_message = ChatMessage.objects.select_related("emotion_analysis").get(
            id=message_id,
            session=session,
            sender=ChatMessage.SenderType.CLIENT,
        )

        analysis = client_message.emotion_analysis

        response_text = CBTResponseService.generate(
            message_text=client_message.content,
            detected_emotion=analysis.detected_emotion,
            mood_bucket=analysis.mood_bucket,
            crisis_detected=analysis.crisis_detected,
        )

        assistant_message = ChatMessageService.create_assistant_message(
            session=session,
            content=response_text,
        )

        return {
            "assistant_message_id": str(assistant_message.id),
            "response": response_text,
        }