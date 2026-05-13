from datetime import timedelta
from unittest.mock import patch

from asgiref.sync import async_to_sync
from django.core.cache import cache
from django.test import TestCase
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError

from features.appointments.models import Appointment
from features.clients.models import Client
from features.slots.models import Slot
from features.therapist_messages.models import Conversation, Message
from features.therapist_messages.services import TherapistMessagingService
from features.therapists.models import TherapistProfile
from features.users.models import User

try:
    from channels.testing import WebsocketCommunicator
    from channels.routing import URLRouter

    from .routing import websocket_urlpatterns
except Exception:  # pragma: no cover
    WebsocketCommunicator = None
    URLRouter = None
    websocket_urlpatterns = []


class TherapistMessagesServiceTests(TestCase):
    def setUp(self):
        cache.clear()
        self.now = timezone.now().replace(second=0, microsecond=0)
        self.therapist_user = User.objects.create_user(
            email="therapist1@test.com",
            name="Therapist One",
            password="pass123",
            role=User.Role.THERAPIST,
        )
        self.therapist = TherapistProfile.objects.create(user=self.therapist_user)
        self.client_user = User.objects.create_user(
            email="client1@test.com",
            name="Client One",
            password="pass123",
            role=User.Role.CLIENT,
        )
        self.client_profile = Client.objects.create(
            user=self.client_user,
            emergency_contact_number="123",
        )
        self._slot_counter = 0

    def _create_slot(self, when, therapist=None):
        self._slot_counter += 1
        return Slot.objects.create(
            therapist=therapist or self.therapist,
            start_time=when + timedelta(minutes=self._slot_counter),
            duration=45,
            is_booked=True,
        )

    def _create_appointment(self, *, status=Appointment.AppointmentStatus.SCHEDULED, when=None):
        when = when or self.now
        return Appointment.objects.create(
            client=self.client_profile,
            therapist=self.therapist,
            slot=self._create_slot(when),
            scheduled_start=when,
            scheduled_end=when + timedelta(minutes=45),
            status=status,
        )

    def test_conversation_created_only_if_appointment_active(self):
        self._create_appointment(status=Appointment.AppointmentStatus.SCHEDULED)
        result = TherapistMessagingService.send_message(
            sender_user=self.therapist_user,
            therapist=self.therapist,
            client_id=self.client_user.id,
            text="Hello",
        )
        self.assertTrue(Conversation.objects.filter(id=result["conversation_id"]).exists())

    def test_no_duplicate_conversations(self):
        self._create_appointment(status=Appointment.AppointmentStatus.SCHEDULED)
        first = TherapistMessagingService.send_message(
            sender_user=self.therapist_user,
            therapist=self.therapist,
            client_id=self.client_user.id,
            text="First",
        )
        second = TherapistMessagingService.send_message(
            sender_user=self.therapist_user,
            therapist=self.therapist,
            client_id=self.client_user.id,
            text="Second",
        )
        self.assertEqual(first["conversation_id"], second["conversation_id"])
        self.assertEqual(Conversation.objects.count(), 1)

    def test_inactive_appointment_blocks_creation(self):
        self._create_appointment(status=Appointment.AppointmentStatus.CANCELLED)
        with self.assertRaises(PermissionDenied):
            TherapistMessagingService.send_message(
                sender_user=self.therapist_user,
                therapist=self.therapist,
                client_id=self.client_user.id,
                text="Blocked",
            )

    def test_send_message_requires_text_or_attachment(self):
        self._create_appointment(status=Appointment.AppointmentStatus.SCHEDULED)
        with self.assertRaises(ValidationError):
            TherapistMessagingService.send_message(
                sender_user=self.therapist_user,
                therapist=self.therapist,
                client_id=self.client_user.id,
                text="",
                attachment_url="",
            )

    def test_message_stored_correctly(self):
        self._create_appointment(status=Appointment.AppointmentStatus.SCHEDULED)
        result = TherapistMessagingService.send_message(
            sender_user=self.therapist_user,
            therapist=self.therapist,
            client_id=self.client_user.id,
            text="Stored",
        )
        msg = Message.objects.get(id=result["message"]["id"])
        self.assertEqual(msg.text, "Stored")
        self.assertEqual(msg.sender_id, self.therapist_user.id)
        self.assertFalse(msg.is_read)

    def test_send_message_rate_limited(self):
        self._create_appointment(status=Appointment.AppointmentStatus.SCHEDULED)
        original_limit = TherapistMessagingService.RATE_LIMIT_MAX_MESSAGES
        TherapistMessagingService.RATE_LIMIT_MAX_MESSAGES = 2
        try:
            TherapistMessagingService.send_message(
                sender_user=self.therapist_user,
                therapist=self.therapist,
                client_id=self.client_user.id,
                text="One",
            )
            TherapistMessagingService.send_message(
                sender_user=self.therapist_user,
                therapist=self.therapist,
                client_id=self.client_user.id,
                text="Two",
            )
            with self.assertRaises(ValidationError):
                TherapistMessagingService.send_message(
                    sender_user=self.therapist_user,
                    therapist=self.therapist,
                    client_id=self.client_user.id,
                    text="Three",
                )
        finally:
            TherapistMessagingService.RATE_LIMIT_MAX_MESSAGES = original_limit

    def test_unread_count_increases_and_excludes_sender_messages(self):
        self._create_appointment(status=Appointment.AppointmentStatus.SCHEDULED)
        TherapistMessagingService.send_message(
            sender_user=self.therapist_user,
            therapist=self.therapist,
            client_id=self.client_user.id,
            text="Unread test",
        )
        convo_data = TherapistMessagingService.list_conversations(
            therapist=self.therapist,
            current_user=self.therapist_user,
        )
        self.assertEqual(convo_data[0]["unread_count"], 0)

    def test_unread_resets_after_opening_chat_and_marks_read(self):
        self._create_appointment(status=Appointment.AppointmentStatus.SCHEDULED)
        send_data = TherapistMessagingService.send_message(
            sender_user=self.therapist_user,
            therapist=self.therapist,
            client_id=self.client_user.id,
            text="Read me",
        )
        conversation_id = send_data["conversation_id"]
        TherapistMessagingService.message_history(
            actor_user=self.client_user,
            conversation_id=conversation_id,
            limit=50,
            offset=0,
        )
        msg = Message.objects.get(id=send_data["message"]["id"])
        self.assertTrue(msg.is_read)
        self.assertIsNotNone(msg.read_at)

    def test_undo_within_5_min_if_unread_success(self):
        self._create_appointment(status=Appointment.AppointmentStatus.SCHEDULED)
        send_data = TherapistMessagingService.send_message(
            sender_user=self.therapist_user,
            therapist=self.therapist,
            client_id=self.client_user.id,
            text="Undo unread",
        )
        result = TherapistMessagingService.undo_message(
            actor_user=self.therapist_user,
            message_id=send_data["message"]["id"],
        )
        self.assertTrue(result["success"])
        self.assertFalse(Message.objects.filter(id=send_data["message"]["id"]).exists())

    def test_undo_within_1_min_if_read_success(self):
        self._create_appointment(status=Appointment.AppointmentStatus.SCHEDULED)
        send_data = TherapistMessagingService.send_message(
            sender_user=self.therapist_user,
            therapist=self.therapist,
            client_id=self.client_user.id,
            text="Undo read",
        )
        message = Message.objects.get(id=send_data["message"]["id"])
        message.is_read = True
        message.read_at = timezone.now()
        message.save(update_fields=["is_read", "read_at"])
        result = TherapistMessagingService.undo_message(
            actor_user=self.therapist_user,
            message_id=message.id,
        )
        self.assertTrue(result["success"])

    def test_undo_after_time_limit_fails(self):
        self._create_appointment(status=Appointment.AppointmentStatus.SCHEDULED)
        send_data = TherapistMessagingService.send_message(
            sender_user=self.therapist_user,
            therapist=self.therapist,
            client_id=self.client_user.id,
            text="Expire undo",
        )
        message = Message.objects.get(id=send_data["message"]["id"])
        Message.objects.filter(id=message.id).update(
            created_at=timezone.now() - timedelta(minutes=6),
            is_read=False,
        )
        with self.assertRaises(ValidationError):
            TherapistMessagingService.undo_message(
                actor_user=self.therapist_user,
                message_id=message.id,
            )

    def test_cannot_delete_others_message(self):
        self._create_appointment(status=Appointment.AppointmentStatus.SCHEDULED)
        send_data = TherapistMessagingService.send_message(
            sender_user=self.therapist_user,
            therapist=self.therapist,
            client_id=self.client_user.id,
            text="Owner protected",
        )
        with self.assertRaises(PermissionDenied):
            TherapistMessagingService.undo_message(
                actor_user=self.client_user,
                message_id=send_data["message"]["id"],
            )

    def test_therapist_cannot_access_other_therapist_conversation(self):
        self._create_appointment(status=Appointment.AppointmentStatus.SCHEDULED)
        send_data = TherapistMessagingService.send_message(
            sender_user=self.therapist_user,
            therapist=self.therapist,
            client_id=self.client_user.id,
            text="Isolation",
        )
        other_therapist_user = User.objects.create_user(
            email="therapist2@test.com",
            name="Therapist Two",
            password="pass123",
            role=User.Role.THERAPIST,
        )
        TherapistProfile.objects.create(user=other_therapist_user)
        with self.assertRaises(PermissionDenied):
            TherapistMessagingService.message_history(
                actor_user=other_therapist_user,
                conversation_id=send_data["conversation_id"],
            )

    def test_client_cannot_access_another_clients_conversation(self):
        self._create_appointment(status=Appointment.AppointmentStatus.SCHEDULED)
        send_data = TherapistMessagingService.send_message(
            sender_user=self.therapist_user,
            therapist=self.therapist,
            client_id=self.client_user.id,
            text="Private",
        )
        other_client_user = User.objects.create_user(
            email="client2@test.com",
            name="Client Two",
            password="pass123",
            role=User.Role.CLIENT,
        )
        with self.assertRaises(PermissionDenied):
            TherapistMessagingService.message_history(
                actor_user=other_client_user,
                conversation_id=send_data["conversation_id"],
            )

    @patch("features.therapist_messages.services.publish_conversation_event")
    def test_read_receipt_event_emitted(self, mocked_publish):
        self._create_appointment(status=Appointment.AppointmentStatus.SCHEDULED)
        send_data = TherapistMessagingService.send_message(
            sender_user=self.therapist_user,
            therapist=self.therapist,
            client_id=self.client_user.id,
            text="Receipt",
        )
        conversation = Conversation.objects.get(id=send_data["conversation_id"])
        TherapistMessagingService.mark_messages_as_read(
            conversation=conversation,
            user=self.client_user,
        )
        mocked_publish.assert_called()


class TherapistMessagesWebsocketTests(TestCase):
    def setUp(self):
        if not WebsocketCommunicator or not URLRouter:
            self.skipTest("channels.testing not available")
        cache.clear()
        self.therapist_user = User.objects.create_user(
            email="socket.therapist@test.com",
            name="Socket Therapist",
            password="pass123",
            role=User.Role.THERAPIST,
        )
        self.therapist = TherapistProfile.objects.create(user=self.therapist_user)
        self.client_user = User.objects.create_user(
            email="socket.client@test.com",
            name="Socket Client",
            password="pass123",
            role=User.Role.CLIENT,
        )
        self.client_profile = Client.objects.create(
            user=self.client_user,
            emergency_contact_number="456",
        )
        slot = Slot.objects.create(
            therapist=self.therapist,
            start_time=timezone.now(),
            duration=45,
            is_booked=True,
        )
        Appointment.objects.create(
            client=self.client_profile,
            therapist=self.therapist,
            slot=slot,
            scheduled_start=timezone.now(),
            scheduled_end=timezone.now() + timedelta(minutes=45),
            status=Appointment.AppointmentStatus.SCHEDULED,
        )
        send_data = TherapistMessagingService.send_message(
            sender_user=self.therapist_user,
            therapist=self.therapist,
            client_id=self.client_user.id,
            text="Init",
        )
        self.conversation_id = send_data["conversation_id"]
        self.socket_token = TherapistMessagingService.build_websocket_token(
            conversation_id=self.conversation_id,
            user=self.client_user,
        )

    def test_websocket_message_broadcast_and_read_receipt(self):
        application = URLRouter(websocket_urlpatterns)
        communicator = WebsocketCommunicator(
            application,
            f"/ws/chat/{self.conversation_id}/?token={self.socket_token}",
        )
        communicator.scope["user"] = self.client_user
        connected, _ = async_to_sync(communicator.connect)()
        self.assertTrue(connected)

        async_to_sync(communicator.send_json_to)(
            {"type": "messages_read"}
        )
        response = async_to_sync(communicator.receive_json_from)()
        self.assertEqual(response["type"], "messages_read")
        self.assertEqual(response["conversation_id"], self.conversation_id)
        async_to_sync(communicator.disconnect)()

    def test_websocket_typing_indicator(self):
        application = URLRouter(websocket_urlpatterns)
        communicator = WebsocketCommunicator(
            application,
            f"/ws/chat/{self.conversation_id}/?token={self.socket_token}",
        )
        communicator.scope["user"] = self.client_user
        connected, _ = async_to_sync(communicator.connect)()
        self.assertTrue(connected)
        async_to_sync(communicator.send_json_to)(
            {"type": "typing_indicator", "is_typing": True}
        )
        response = async_to_sync(communicator.receive_json_from)()
        self.assertEqual(response["type"], "typing_indicator")
        self.assertEqual(response["conversation_id"], self.conversation_id)
        async_to_sync(communicator.disconnect)()

    def test_websocket_connection_rejects_missing_token(self):
        application = URLRouter(websocket_urlpatterns)
        communicator = WebsocketCommunicator(
            application,
            f"/ws/chat/{self.conversation_id}/",
        )
        communicator.scope["user"] = self.client_user
        connected, _ = async_to_sync(communicator.connect)()
        self.assertFalse(connected)

