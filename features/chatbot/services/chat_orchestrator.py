from django.utils import timezone

from features.chatbot.models.message_emotion_analysis import (
    MessageEmotionAnalysis
)

from .emotion_service import EmotionService
from .crisis_service import CrisisService
from .cbt_response_service import CBTResponseService
from .chat_session_service import ChatSessionService
from .chat_message_service import ChatMessageService


class ChatOrchestrator:

    @staticmethod
    def analyze_message(*, client, message, session_id=None):

        session = ChatSessionService.get_or_create_session(
            client,
            session_id
        )

        client_message = ChatMessageService.create_client_message(
            session,
            message
        )

        emotion_result = EmotionService.detect(
            message
        )

        crisis_result = CrisisService.detect(
            message
        )

        MessageEmotionAnalysis.objects.create(
            message=client_message,
            detected_emotion=emotion_result["detected_emotion"],
            mood_bucket=emotion_result["mood_bucket"],
            confidence_score=emotion_result["confidence_score"],
            intensity=emotion_result["intensity"],
            crisis_detected=crisis_result["detected"],
            crisis_score=crisis_result["score"],
            emotion_scores=emotion_result["emotion_scores"]
        )

        session.latest_emotion = emotion_result["detected_emotion"]
        session.last_message_at = timezone.now()
        session.save()

        return {
            "session_id": str(session.id),
            "message_id": str(client_message.id),
            **emotion_result,
            **crisis_result
        }

    @staticmethod
    def generate_response(*, session_id, message):

        response = CBTResponseService.generate(
            message
        )

        from features.chatbot.models.chat_session import ChatSession

        session = ChatSession.objects.get(
            id=session_id
        )

        assistant_message = (
            ChatMessageService.create_assistant_message(
                session,
                response
            )
        )

        return {
            "assistant_message_id": str(
                assistant_message.id
            ),
            "response": response
        }