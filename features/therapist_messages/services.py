from __future__ import annotations

from datetime import timedelta

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError, NotFound, PermissionDenied

from features.appointments.models import Appointment
from features.therapists.models import TherapistProfile
from features.users.models import User
from .models import Conversation, Message


class TherapistMessagingService:
    """
    Messaging rules:
    - Allowed only when patient has an active appointment window with therapist.
      Active window: scheduled -> until completed/cancelled.
    - Undo is allowed within 5 seconds (delete message).
    """

    @staticmethod
    def _has_active_window(*, therapist: TherapistProfile, patient: User) -> bool:
        return Appointment.objects.filter(
            therapist=therapist,
            client=patient,
            status=Appointment.AppointmentStatus.SCHEDULED,
        ).exists()

    @staticmethod
    def list_conversations(*, therapist: TherapistProfile):
        qs = (
            Conversation.objects.filter(therapist=therapist)
            .select_related("patient")
            .order_by("-last_message_at")
        )
        out = []
        for c in qs:
            patient_name = " ".join(
                p for p in [c.patient.first_name, c.patient.last_name] if p
            ).strip() or c.patient.email
            out.append(
                {
                    "id": c.id,
                    "patient_id": c.patient_id,
                    "patient_name": patient_name,
                    "last_message_at": c.last_message_at,
                }
            )
        return out

    @staticmethod
    def message_history(*, therapist: TherapistProfile, patient_id: int, limit: int = 50):
        try:
            conv = Conversation.objects.get(therapist=therapist, patient_id=patient_id)
        except Conversation.DoesNotExist:
            raise NotFound("Conversation not found.")

        qs = (
            Message.objects.filter(conversation=conv)
            .select_related("sender")
            .order_by("-created_at")[: max(1, min(limit, 200))]
        )
        data = [
            {
                "id": m.id,
                "sender_id": m.sender_id,
                "text": m.text or "",
                "attachment_url": m.attachment_url or "",
                "created_at": m.created_at,
            }
            for m in reversed(list(qs))
        ]
        return {"conversation_id": conv.id, "patient_id": patient_id, "messages": data}

    @staticmethod
    @transaction.atomic
    def send_message(
        *,
        therapist: TherapistProfile,
        therapist_user: User,
        patient_id: int,
        text: str = "",
        attachment_url: str = "",
    ):
        if not text and not attachment_url:
            raise ValidationError("Message text or attachment_url is required.")

        try:
            patient = User.objects.get(id=patient_id)
        except User.DoesNotExist:
            raise NotFound("Patient not found.")

        if patient.role not in (User.Role.PATIENT, User.Role.CLIENT):
            raise ValidationError("Target user is not a patient.")

        if not TherapistMessagingService._has_active_window(
            therapist=therapist, patient=patient
        ):
            raise PermissionDenied(
                "Messaging is allowed only with patients who have an active scheduled appointment."
            )

        conv, _ = Conversation.objects.select_for_update().get_or_create(
            therapist=therapist, patient=patient
        )

        msg = Message.objects.create(
            conversation=conv,
            sender=therapist_user,
            text=text or "",
            attachment_url=attachment_url or "",
        )
        conv.last_message_at = msg.created_at
        conv.save(update_fields=["last_message_at"])

        return {
            "conversation_id": conv.id,
            "message": {
                "id": msg.id,
                "sender_id": msg.sender_id,
                "text": msg.text,
                "attachment_url": msg.attachment_url,
                "created_at": msg.created_at,
            },
        }

    @staticmethod
    @transaction.atomic
    def undo_message(*, therapist: TherapistProfile, therapist_user: User, message_id: int):
        try:
            msg = (
                Message.objects.select_for_update()
                .select_related("conversation")
                .get(id=message_id, conversation__therapist=therapist)
            )
        except Message.DoesNotExist:
            raise NotFound("Message not found.")

        if msg.sender_id != therapist_user.id:
            raise PermissionDenied("You can only undo your own messages.")

        if timezone.now() - msg.created_at > timedelta(seconds=5):
            raise ValidationError("Undo window has expired.")

        msg.delete()
        return {"success": True}

