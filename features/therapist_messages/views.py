from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError
from rest_framework import status

from django.db.models import Count, Max, Q 

from features.therapists.validators import IsTherapistAccountHolder
from features.appointments.models import Appointment
from .serializers import (
    ConversationSerializer,
    MessageHistorySerializer,
    SendMessageSerializer,
)
from .services import TherapistMessagingService
from .models import Conversation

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
        data = TherapistMessagingService.list_conversations(
            therapist=therapist,
            current_user=request.user,
        )
        serializer = ConversationSerializer(instance=data, many=True)
        return Response({"data": serializer.data}, status=status.HTTP_200_OK)


class MessageHistoryView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

    @extend_schema(responses={"200": {"type": "object"}})
    def get(self, request, conversation_id: int):
        try:
            limit = int(request.query_params.get("limit", "50"))
            offset = int(request.query_params.get("offset", "0"))
        except Exception:
            raise ValidationError("limit and offset must be integers")

        data = TherapistMessagingService.message_history(
            actor_user=request.user,
            conversation_id=conversation_id,
            limit=limit,
            offset=offset,
        )
        serializer = MessageHistorySerializer(instance=data)
        return Response(serializer.data, status=status.HTTP_200_OK)


class SendMessageView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

    @extend_schema(request=SendMessageSerializer, responses={"200": {"type": "object"}})
    def post(self, request):
        therapist = request.user.therapist_profile
        serializer = SendMessageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payload = serializer.validated_data
        data = TherapistMessagingService.send_message(
            sender_user=request.user,
            therapist=therapist,
            client_id=payload.get("client_id"),
            conversation_id=payload.get("conversation_id"),
            text=payload.get("text", ""),
            attachment_url=payload.get("attachment_url", ""),
        )
        return Response(data, status=status.HTTP_200_OK)


class UndoMessageView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

    @extend_schema(responses={"200": {"type": "object"}})
    def post(self, request, message_id: int):
        data = TherapistMessagingService.undo_message(
            actor_user=request.user,
            message_id=message_id,
        )
        return Response(data, status=status.HTTP_200_OK)


class MarkConversationReadView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

    @extend_schema(responses={"200": {"type": "object"}})
    def post(self, request, conversation_id: int):
        conversation = TherapistMessagingService._get_conversation_for_actor(
            conversation_id=conversation_id,
            actor_user=request.user,
        )
        updated = TherapistMessagingService.mark_messages_as_read(
            conversation=conversation,
            user=request.user,
        )
        unread_count = conversation.messages.filter(is_read=False).exclude(
            sender=request.user
        ).count()
        return Response(
            {
                "conversation_id": conversation.id,
                "updated": updated,
                "unread_count": unread_count,
            },
            status=status.HTTP_200_OK,
        )


class ConversationSocketTokenView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

    @extend_schema(responses={"200": {"type": "object"}})
    def get(self, request, conversation_id: int):
        conversation = TherapistMessagingService._get_conversation_for_actor(
            conversation_id=conversation_id,
            actor_user=request.user,
        )
        token = TherapistMessagingService.build_websocket_token(
            conversation_id=conversation.id,
            user=request.user,
        )
        return Response(
            {"conversation_id": conversation.id, "token": token},
            status=status.HTTP_200_OK,
        )

#Client-specific views 
class ClientConversationsView(APIView):
    """For clients to see their conversations with therapists"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        active_appointments = Appointment.objects.filter(
            client__user=request.user,
            status__in=[
                Appointment.AppointmentStatus.SCHEDULED,
                Appointment.AppointmentStatus.RESCHEDULED,
            ],
        ).select_related('therapist')
        
        for appt in active_appointments:
            Conversation.objects.get_or_create(
                therapist=appt.therapist,
                client=request.user,
            )
        qs = (
            Conversation.objects.filter(client=request.user)
            .select_related("therapist__user")
            .annotate(
                unread_count=Count(
                    "messages",
                    filter=Q(messages__is_read=False) & ~Q(messages__sender=request.user),
                ),
                last_message_at_fallback=Max("messages__created_at"),
            )
            .order_by("-last_message_at")
        )
        
        data = []
        for c in qs:
            therapist_user = c.therapist.user
            therapist_name = TherapistMessagingService._resolve_name(therapist_user)
            
            data.append({
                "id": c.id,
                "client_id": c.client_id,
                "client_name": therapist_name,
                "last_message_at": c.last_message_at_fallback or c.last_message_at,
                "unread_count": int(c.unread_count or 0),
            })
        
        serializer = ConversationSerializer(instance=data, many=True)
        return Response({"data": serializer.data}, status=status.HTTP_200_OK)


class ClientMessageHistoryView(APIView):
    """For clients to view message history"""
    permission_classes = [IsAuthenticated]

    def get(self, request, conversation_id: int):
        try:
            limit = int(request.query_params.get("limit", "50"))
            offset = int(request.query_params.get("offset", "0"))
        except Exception:
            raise ValidationError("limit and offset must be integers")

        data = TherapistMessagingService.message_history(
            actor_user=request.user,
            conversation_id=conversation_id,
            limit=limit,
            offset=offset,
        )
        serializer = MessageHistorySerializer(instance=data)
        return Response(serializer.data, status=status.HTTP_200_OK)


class ClientSendMessageView(APIView):
    """For clients to send messages"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = SendMessageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payload = serializer.validated_data
        
        # Clients don't need therapist parameter
        data = TherapistMessagingService.send_message(
            sender_user=request.user,
            conversation_id=payload.get("conversation_id"),
            text=payload.get("text", ""),
            attachment_url=payload.get("attachment_url", ""),
        )
        return Response(data, status=status.HTTP_200_OK)


class ClientUndoMessageView(APIView):
    """For clients to undo messages"""
    permission_classes = [IsAuthenticated]

    def post(self, request, message_id: int):
        data = TherapistMessagingService.undo_message(
            actor_user=request.user,
            message_id=message_id,
        )
        return Response(data, status=status.HTTP_200_OK)


class ClientMarkConversationReadView(APIView):
    """For clients to mark conversations as read"""
    permission_classes = [IsAuthenticated]

    def post(self, request, conversation_id: int):
        conversation = TherapistMessagingService._get_conversation_for_actor(
            conversation_id=conversation_id,
            actor_user=request.user,
        )
        updated = TherapistMessagingService.mark_messages_as_read(
            conversation=conversation,
            user=request.user,
        )
        unread_count = conversation.messages.filter(is_read=False).exclude(
            sender=request.user
        ).count()
        return Response(
            {
                "conversation_id": conversation.id,
                "updated": updated,
                "unread_count": unread_count,
            },
            status=status.HTTP_200_OK,
        )


class ClientSocketTokenView(APIView):
    """For clients to get WebSocket tokens"""
    permission_classes = [IsAuthenticated]

    def get(self, request, conversation_id: int):
        conversation = TherapistMessagingService._get_conversation_for_actor(
            conversation_id=conversation_id,
            actor_user=request.user,
        )
        token = TherapistMessagingService.build_websocket_token(
            conversation_id=conversation.id,
            user=request.user,
        )
        return Response(
            {"conversation_id": conversation.id, "token": token},
            status=status.HTTP_200_OK,
        )