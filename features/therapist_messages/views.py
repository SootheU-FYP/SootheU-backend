from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError

from features.therapists.validators import IsTherapistAccountHolder
from .serializers import SendMessageSerializer
from .services import TherapistMessagingService

try:
    from drf_spectacular.utils import extend_schema
except Exception:  # pragma: no cover
    def extend_schema(*args, **kwargs):  # type: ignore
        def decorator(func):
            return func

        return decorator


class ConversationsView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

    @extend_schema(responses={"200": {"type": "array"}})
    def get(self, request):
        therapist = request.user.therapist_profile
        data = TherapistMessagingService.list_conversations(therapist=therapist)
        return Response({"data": data})


class MessageHistoryView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

    @extend_schema(responses={"200": {"type": "object"}})
    def get(self, request, patient_id: int):
        therapist = request.user.therapist_profile
        try:
            limit = int(request.query_params.get("limit", "50"))
        except Exception:
            raise ValidationError("limit must be an integer")

        data = TherapistMessagingService.message_history(
            therapist=therapist, patient_id=patient_id, limit=limit
        )
        return Response(data)


class SendMessageView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

    @extend_schema(request=SendMessageSerializer, responses={"200": {"type": "object"}})
    def post(self, request):
        therapist = request.user.therapist_profile
        serializer = SendMessageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payload = serializer.validated_data
        data = TherapistMessagingService.send_message(
            therapist=therapist,
            therapist_user=request.user,
            patient_id=payload["patient_id"],
            text=payload.get("text", ""),
            attachment_url=payload.get("attachment_url", ""),
        )
        return Response(data)


class UndoMessageView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

    @extend_schema(responses={"200": {"type": "object"}})
    def post(self, request, message_id: int):
        therapist = request.user.therapist_profile
        data = TherapistMessagingService.undo_message(
            therapist=therapist, therapist_user=request.user, message_id=message_id
        )
        return Response(data)

