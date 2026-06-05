from __future__ import annotations

import logging
from datetime import timedelta

from django.core.cache import cache
from django.core import signing
from django.db.models import Count, Max, Q
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError, NotFound, PermissionDenied

from features.appointments.models import Appointment
from features.therapists.models import TherapistProfile
from features.users.models import User
from .models import Conversation, Message
from .tasks import publish_conversation_event

logger = logging.getLogger(__name__)


class TherapistMessagingService:
    ALLOWED_APPOINTMENT_STATUSES = {
        Appointment.AppointmentStatus.SCHEDULED,
        Appointment.AppointmentStatus.RESCHEDULED,
    }
    READ_UNDO_WINDOW_SECONDS = 60
    UNREAD_UNDO_WINDOW_SECONDS = 300
    RATE_LIMIT_WINDOW_SECONDS = 60
    RATE_LIMIT_MAX_MESSAGES = 30
    WS_TOKEN_MAX_AGE_SECONDS = 300
    WS_TOKEN_SALT = "therapist-messages-ws-token"

    # Add this new method inside TherapistMessagingService class
    @classmethod
    def _sync_conversations_for_therapist(cls, therapist: TherapistProfile):
        """Auto-create conversations for all active appointments"""
        from features.appointments.models import Appointment
        
        active_appointments = Appointment.objects.filter(
            therapist=therapist,
            status__in=cls.ALLOWED_APPOINTMENT_STATUSES,
        ).select_related('client__user')
        
        for appt in active_appointments:
            Conversation.objects.get_or_create(
                therapist=therapist,
                client=appt.client.user,
            )
    @staticmethod
    def _resolve_name(user: User) -> str:
        first_name = getattr(user, "first_name", "") or ""
        last_name = getattr(user, "last_name", "") or ""
        full_name = f"{first_name} {last_name}".strip()
        if full_name:
            return full_name
        if getattr(user, "name", None):
            return user.name
        return user.email

    @staticmethod
    def _is_client_user(user: User) -> bool:
        return user.role == User.Role.CLIENT

    @classmethod
    def _has_active_window(cls, *, therapist: TherapistProfile, client_user: User) -> bool:
        return Appointment.objects.filter(
            therapist=therapist,
            client__user=client_user,
            status__in=cls.ALLOWED_APPOINTMENT_STATUSES,
        ).exists()

    @staticmethod
    def _get_conversation_for_actor(*, conversation_id: int, actor_user: User) -> Conversation:
        if actor_user.role == User.Role.THERAPIST:
            try:
                return Conversation.objects.select_related("therapist", "client").get(
                    id=conversation_id,
                    therapist__user=actor_user,
                )
            except Conversation.DoesNotExist:
                logger.warning(
                    "Therapist conversation access denied",
                    extra={"conversation_id": conversation_id, "user_id": actor_user.id},
                )
                raise PermissionDenied("Conversation access denied.")
        if actor_user.role == User.Role.CLIENT:
            try:
                return Conversation.objects.select_related("therapist", "client").get(
                    id=conversation_id,
                    client=actor_user,
                )
            except Conversation.DoesNotExist:
                logger.warning(
                    "Client conversation access denied",
                    extra={"conversation_id": conversation_id, "user_id": actor_user.id},
                )
                raise PermissionDenied("Conversation access denied.")
        raise PermissionDenied("Messaging is only available for therapist/client users.")

    @classmethod
    def build_websocket_token(cls, *, conversation_id: int, user: User) -> str:
        return signing.dumps(
            {"conversation_id": int(conversation_id), "user_id": int(user.id)},
            salt=cls.WS_TOKEN_SALT,
        )

    @classmethod
    def validate_websocket_token(
        cls,
        *,
        token: str,
        conversation_id: int,
        user: User,
    ) -> bool:
        try:
            payload = signing.loads(
                token,
                salt=cls.WS_TOKEN_SALT,
                max_age=cls.WS_TOKEN_MAX_AGE_SECONDS,
            )
        except Exception:
            return False
        return (
            int(payload.get("conversation_id", -1)) == int(conversation_id)
            and int(payload.get("user_id", -1)) == int(user.id)
        )

    @classmethod
    def list_conversations(cls, *, therapist: TherapistProfile, current_user: User):
        cls._sync_conversations_for_therapist(therapist)
        qs = (
            Conversation.objects.filter(therapist=therapist)
            .select_related("client")
            .annotate(
                unread_count=Count(
                    "messages",
                    filter=Q(messages__is_read=False) & ~Q(messages__sender=current_user),
                ),
                last_message_at_fallback=Max("messages__created_at"),
            )
            .order_by("-last_message_at")
        )
        out = []
        for c in qs:
            client_name = cls._resolve_name(c.client)
            out.append(
                {
                    "id": c.id,
                    "client_id": c.client_id,
                    "client_name": client_name,
                    "last_message_at": c.last_message_at_fallback or c.last_message_at,
                    "unread_count": int(c.unread_count or 0),
                }
            )
        return out

    @classmethod
    def mark_messages_as_read(cls, *, conversation: Conversation, user: User) -> int:
        now = timezone.now()
        updated = Message.objects.filter(
            conversation=conversation,
            is_read=False,
        ).exclude(sender=user).update(is_read=True, read_at=now)
        if updated:
            unread_count = Message.objects.filter(
                conversation=conversation,
                is_read=False,
            ).exclude(sender=user).count()
            publish_conversation_event(
                conversation_id=conversation.id,
                payload={
                    "type": "messages_read",
                    "conversation_id": conversation.id,
                    "unread_count": unread_count,
                },
            )
        return updated

    @classmethod
    def message_history(
        cls,
        *,
        actor_user: User,
        conversation_id: int,
        limit: int = 50,
        offset: int = 0,
    ):
        conv = cls._get_conversation_for_actor(
            conversation_id=conversation_id,
            actor_user=actor_user,
        )
        cls.mark_messages_as_read(conversation=conv, user=actor_user)
        safe_limit = max(1, min(limit, 200))
        safe_offset = max(0, offset)
        qs = (
            Message.objects.filter(conversation=conv)
            .select_related("sender")
            .order_by("-created_at")[safe_offset : safe_offset + safe_limit]
        )
        data = [
            {
                "id": m.id,
                "conversation_id": m.conversation_id,
                "sender_id": m.sender_id,
                "text": m.text or "",
                "attachment_url": m.attachment_url or "",
                "is_read": m.is_read,
                "read_at": m.read_at,
                "created_at": m.created_at,
            }
            for m in reversed(list(qs))
        ]
        return {"conversation_id": conv.id, "client_id": conv.client_id, "messages": data}

    @classmethod
    @transaction.atomic
    def send_message(
        cls,
        *,
        sender_user: User,
        therapist: TherapistProfile | None = None,
        client_id: int | None = None,
        conversation_id: int | None = None,
        text: str = "",
        attachment_url: str = "",
    ):
        if not text and not attachment_url:
            raise ValidationError("Message text or attachment_url is required.")

        conv = None
        if conversation_id:
            conv = cls._get_conversation_for_actor(
                conversation_id=conversation_id,
                actor_user=sender_user,
            )
            therapist = conv.therapist
        if client_id and not conv:
            try:
                client_user = User.objects.get(id=client_id)
            except User.DoesNotExist:
                raise NotFound("Client not found.")
            if not cls._is_client_user(client_user):
                raise ValidationError("Target user is not a client.")
            if sender_user.role == User.Role.THERAPIST:
                if therapist is None:
                    therapist = sender_user.therapist_profile
            elif sender_user.role == User.Role.CLIENT:
                if client_user.id != sender_user.id:
                    raise PermissionDenied("Clients can only send in their own conversations.")
                if therapist is None:
                    raise ValidationError("therapist context is required for client messages.")
            else:
                raise PermissionDenied("Messaging is only available for therapist/client users.")
            if not cls._has_active_window(therapist=therapist, client_user=client_user):
                raise PermissionDenied("Messaging is not active for this appointment relationship.")
            conv, _ = Conversation.objects.select_for_update().get_or_create(
                therapist=therapist,
                client=client_user,
            )
        elif conv and therapist and not cls._has_active_window(
            therapist=therapist,
            client_user=conv.client,
        ):
            raise PermissionDenied("Messaging is not active for this appointment relationship.")

        if conv is None:
            raise ValidationError("Unable to resolve conversation.")

        rate_key = f"chat_rate:{sender_user.id}:{conv.id}"
        current_count = cache.get(rate_key, 0)
        if current_count >= cls.RATE_LIMIT_MAX_MESSAGES:
            logger.warning(
                "Chat rate limit exceeded",
                extra={"conversation_id": conv.id, "user_id": sender_user.id},
            )
            raise ValidationError("Rate limit exceeded. Please try again shortly.")

        msg = Message.objects.create(
            conversation=conv,
            sender=sender_user,
            text=text or "",
            attachment_url=attachment_url or "",
        )
        conv.last_message_at = msg.created_at
        conv.save(update_fields=["last_message_at"])
        if current_count == 0:
            cache.set(rate_key, 1, cls.RATE_LIMIT_WINDOW_SECONDS)
        else:
            try:
                cache.incr(rate_key)
            except ValueError:
                cache.set(rate_key, current_count + 1, cls.RATE_LIMIT_WINDOW_SECONDS)
        unread_count = Message.objects.filter(conversation=conv, is_read=False).exclude(
            sender=sender_user
        ).count()
        message_payload = {
            "id": msg.id,
            "conversation_id": msg.conversation_id,
            "sender_id": msg.sender_id,
            "text": msg.text,
            "attachment_url": msg.attachment_url,
            "is_read": msg.is_read,
            "read_at": msg.read_at,
            "created_at": msg.created_at,
        }
        publish_conversation_event(
            conversation_id=conv.id,
            payload={
                "type": "new_message",
                "conversation_id": conv.id,
                "message": message_payload,
                "unread_count": unread_count,
            },
        )

        return {
            "conversation_id": conv.id,
            "message": message_payload,
            "unread_count": unread_count,
        }

    @classmethod
    @transaction.atomic
    def undo_message(cls, *, actor_user: User, message_id: int):
        try:
            msg = (
                Message.objects.select_for_update()
                .select_related("conversation")
                .get(id=message_id)
            )
        except Message.DoesNotExist:
            raise NotFound("Message not found.")

        cls._get_conversation_for_actor(
            conversation_id=msg.conversation_id,
            actor_user=actor_user,
        )

        if msg.sender_id != actor_user.id:
            logger.warning(
                "Undo rejected: non-owner",
                extra={
                    "message_id": message_id,
                    "conversation_id": msg.conversation_id,
                    "user_id": actor_user.id,
                },
            )
            raise PermissionDenied("You can only undo your own messages.")

        undo_window = (
            timedelta(seconds=cls.UNREAD_UNDO_WINDOW_SECONDS)
            if not msg.is_read
            else timedelta(seconds=cls.READ_UNDO_WINDOW_SECONDS)
        )
        if timezone.now() - msg.created_at > undo_window:
            logger.info(
                "Undo rejected: window expired",
                extra={
                    "message_id": message_id,
                    "conversation_id": msg.conversation_id,
                    "user_id": actor_user.id,
                },
            )
            raise ValidationError("Undo window has expired.")

        conv = msg.conversation
        msg.delete()
        last = Message.objects.filter(conversation=conv).order_by("-created_at").first()
        conv.last_message_at = last.created_at if last else timezone.now()
        conv.save(update_fields=["last_message_at"])
        unread_count = Message.objects.filter(conversation=conv, is_read=False).exclude(
            sender=actor_user
        ).count()
        publish_conversation_event(
            conversation_id=conv.id,
            payload={
                "type": "message_deleted",
                "conversation_id": conv.id,
                "message_id": message_id,
                "unread_count": unread_count,
            },
        )
        return {
            "success": True,
            "conversation_id": conv.id,
            "unread_count": unread_count,
        }

