from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from features.chatbot.serializers import (
    AnalyzeMessageSerializer,
    GenerateResponseSerializer
)

from features.chatbot.services.chat_orchestrator import (
    ChatOrchestrator
)


class AnalyzeMessageAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        serializer = AnalyzeMessageSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        result = ChatOrchestrator.analyze_message(
            client=request.user.client_profile,
            message=serializer.validated_data["message"],
            session_id=serializer.validated_data.get(
                "session_id"
            )
        )

        return Response(result)


class GenerateResponseAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        serializer = GenerateResponseSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        result = ChatOrchestrator.generate_response(
            session_id=serializer.validated_data[
                "session_id"
            ],
            message=serializer.validated_data[
                "message"
            ]
        )

        return Response(result)