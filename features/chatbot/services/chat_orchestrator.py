from django.db import transaction
from django.utils import timezone

from features.chatbot.models.chat_message import ChatMessage
from features.chatbot.models.message_emotion_analysis import MessageEmotionAnalysis

from features.chatbot.services.chat_session_service import ChatSessionService
from features.chatbot.services.chat_message_service import ChatMessageService
from features.chatbot.services.crisis_service import CrisisService
from features.chatbot.services.emotion_service import EmotionService
from features.chatbot.services.cbt_response_service import CBTResponseService

from features.mood_trackers.services import EmotionService as MoodTrackerService
from features.mood_trackers.models import EmotionRecord


class ChatOrchestrator:

    @staticmethod
    @transaction.atomic
    def chat(*, client, message, session_id=None):

        # 1. Session
        session = ChatSessionService.get_or_create_session(
            client=client,
            session_id=session_id
        )

        # 2. Store user message
        user_msg = ChatMessageService.create_client_message(
            session=session,
            content=message
        )

        if not session.title:
            session.title = message[:50]
            session.save(update_fields=["title"])

        # 3. AI: Emotion + Crisis (parallel logic conceptually)
        emotion = EmotionService.detect(message)
        crisis = CrisisService.detect(message)

        # 4. Store analysis
        analysis = MessageEmotionAnalysis.objects.create(
            message=user_msg,
            detected_emotion=emotion["detected_emotion"],
            mood_bucket=emotion["mood_bucket"],
            confidence_score=emotion["confidence_score"],
            intensity=emotion["intensity"],
            emotion_scores=emotion["emotion_scores"],
            crisis_detected=crisis["crisis_detected"],
            crisis_score=crisis["crisis_score"],
        )

        # 5. Mood tracking record (side-effect, still atomic)
        MoodTrackerService.create_record(
            client=client,
            data={
                "emotion": emotion["detected_emotion"],
                "intensity": emotion["intensity"],
                "source": EmotionRecord.Source.AI,
                "note": message,
                "detected_at": timezone.now(),
            },
        )

        # 6. CBT response generation (now SAME FLOW)
        response_text = CBTResponseService.generate(
            message_text=message,
            detected_emotion=emotion["detected_emotion"],
            mood_bucket=emotion["mood_bucket"],
            crisis_detected=crisis["crisis_detected"],
        )

        assistant_msg = ChatMessageService.create_assistant_message(
            session=session,
            content=response_text
        )

        # 7. Session update
        session.latest_emotion = emotion["detected_emotion"]
        session.last_message_at = timezone.now()
        session.save(update_fields=["latest_emotion", "last_message_at", "updated_at"])

        # 8. Single response payload
        return {
            "session_id": str(session.id),

            "user_message": {
                "id": str(user_msg.id),
                "content": user_msg.content
            },

            "assistant_message": {
                "id": str(assistant_msg.id),
                "content": response_text
            },

            "analysis": {
                **emotion,
                **crisis
            }
        }