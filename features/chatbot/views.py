from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from features.chatbot.models.chat_session import ChatSession
from features.chatbot.serializers import ChatSerializer, ChatSessionListSerializer, ChatMessageSerializer, ChatResponseSerializer
from features.chatbot.services.chat_orchestrator import ChatOrchestrator
from features.chatbot.services.chat_session_service import ChatSessionService
from features.chatbot.services.chat_message_service import ChatMessageService

class ChatAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChatSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        result = ChatOrchestrator.chat(
            client=request.user.client_profile,
            message=serializer.validated_data["message"],
            session_id=serializer.validated_data.get("session_id"),
        )
        response_serializer = ChatResponseSerializer(result)

        return Response(response_serializer.data)
    
    
class ChatSessionListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):

        sessions = ChatSessionService.list_sessions(
            client=request.user.client_profile
        )

        serializer = ChatSessionListSerializer(sessions, many=True)

        return Response(serializer.data)
    
class ChatSessionDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, session_id):

        session = ChatSession.objects.get(
            id=session_id,
            client=request.user.client_profile
        )

        messages = ChatMessageService.get_session_messages(
            session=session
        )

        serializer = ChatMessageSerializer(messages, many=True)

        return Response({
            "session_id": str(session.id),
            "messages": serializer.data
        })