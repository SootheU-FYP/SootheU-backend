from features.chatbot.models.chat_message import ChatMessage


class ChatMessageService:

    @staticmethod
    def create_client_message(session, content):

        return ChatMessage.objects.create(
            session=session,
            sender=ChatMessage.SenderType.CLIENT,
            content=content
        )

    @staticmethod
    def create_assistant_message(session, content):

        return ChatMessage.objects.create(
            session=session,
            sender=ChatMessage.SenderType.ASSISTANT,
            content=content
        )
    
    @staticmethod
    def get_session_messages(*, session):
        return ChatMessage.objects.filter(
            session=session
        ).select_related(
            "emotion_analysis"
        ).order_by("created_at")