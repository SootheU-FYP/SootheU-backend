from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import NotFound
from rest_framework import status

from features.appointment_sessions.models import AppointmentSession
from features.appointment_sessions.services.session_services import SessionServices
from features.appointment_sessions.serializers import (
    JoinSessionResponseSerializer,
    EndSessionResponseSerializer
)


class JoinSessionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, session_id):

        try:
            session = AppointmentSession.objects.get(id=session_id)
        except session.DoesNotExist:
            raise NotFound("session does not exist")
        data = SessionServices.join_session(session, request.user)

        response_data = {
            "message": "Session joined successfully",
            "meeting_link": data["meeting_link"],
            "status": data["status"],
        }

        serializer = JoinSessionResponseSerializer(response_data)

        return Response(serializer.data, status=status.HTTP_200_OK)


class EndSessionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, session_id):
        try:
            session = AppointmentSession.objects.get(id=session_id)
        except session.DoesNotExist:
            raise NotFound("session does not exist")
        SessionServices.end_session(session, request.user)

        response_data = {
            "message": "Session ended successfully",
            "status": "COMPLETED",
        }

        serializer = EndSessionResponseSerializer(response_data)

        return Response(serializer.data, status=status.HTTP_200_OK)