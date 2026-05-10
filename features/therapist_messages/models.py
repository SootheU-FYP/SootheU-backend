from django.db import models
from django.utils import timezone

from features.therapists.models import TherapistProfile
from features.users.models import User


class Conversation(models.Model):
    therapist = models.ForeignKey(
        TherapistProfile,
        on_delete=models.CASCADE,
        related_name="conversations",
        db_index=True,
    )
    client = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="therapist_conversations",
        db_index=True,
        limit_choices_to={"role__in": [User.Role.CLIENT]},
    )
    created_at = models.DateTimeField(auto_now_add=True)
    last_message_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["therapist", "client"],
                name="unique_conversation_per_therapist_client",
            )
        ]
        indexes = [
            models.Index(fields=["therapist", "last_message_at"]),
        ]

    def __str__(self):
        return f"{self.therapist.user.email} ↔ {self.client.email}"


class Message(models.Model):
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="messages",
    )
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="sent_messages",
    )
    text = models.TextField(blank=True)
    attachment_url = models.URLField(blank=True)
    is_read = models.BooleanField(default=False, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        indexes = [
            models.Index(fields=["conversation", "created_at"]),
            models.Index(fields=["conversation", "is_read", "created_at"]),
        ]

    def __str__(self):
        return f"Message {self.id} in conversation {self.conversation_id}"

