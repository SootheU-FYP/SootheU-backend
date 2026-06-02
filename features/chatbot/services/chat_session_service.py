from features.chatbot.models.chat_session import ChatSession


class ChatSessionService:

    @staticmethod
    def get_or_create_session(client, session_id=None):

        if session_id:
            return ChatSession.objects.get(
                id=session_id,
                client=client,
                is_active=True
            )

        return ChatSession.objects.create(
            client=client
        )
    
    @staticmethod
    def list_sessions(*, client):
        return ChatSession.objects.filter(
            client=client,
            is_active=True
        ).order_by("-updated_at")