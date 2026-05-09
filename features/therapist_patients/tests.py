from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.exceptions import NotFound
from rest_framework.test import APITestCase

from features.appointments.models import Appointment
from features.clients.models import Client
from features.intake_forms.models import IntakeForm
from features.slots.models import Slot
from features.therapist_patients.services import TherapistPatientsService
from features.therapists.models import TherapistProfile
from features.users.models import User


class TherapistPatientsServiceTestSuite(TestCase):
    def setUp(self):
        self.now = timezone.now().replace(minute=0, second=0, microsecond=0)
        self.therapist_user = User.objects.create_user(
            email="therapist@test.com",
            name="Therapist User",
            password="pass123",
            role=User.Role.THERAPIST,
        )
        self.therapist = TherapistProfile.objects.create(user=self.therapist_user)
        self._slot_index = 0

    def _create_client(self, suffix):
        user = User.objects.create_user(
            email=f"client{suffix}@test.com",
            name=f"Client {suffix}",
            password="pass123",
            role=User.Role.CLIENT,
        )
        return Client.objects.create(user=user, emergency_contact_number="123")

    def _create_appointment(
        self,
        *,
        client,
        when,
        status_value=Appointment.AppointmentStatus.SCHEDULED,
    ):
        self._slot_index += 1
        slot = Slot.objects.create(
            therapist=self.therapist,
            start_time=when + timedelta(minutes=self._slot_index),
            duration=45,
            is_booked=True,
        )
        return Appointment.objects.create(
            client=client,
            therapist=self.therapist,
            slot=slot,
            scheduled_start=when,
            scheduled_end=when + timedelta(minutes=45),
            status=status_value,
        )

    def test_list_clients_returns_latest_sorted_and_paginated(self):
        clients = [self._create_client(i) for i in range(12)]
        for i, client in enumerate(clients):
            self._create_appointment(client=client, when=self.now - timedelta(days=i))

        first_page = TherapistPatientsService.list_clients(
            therapist=self.therapist,
            limit=10,
            offset=0,
        )
        second_page = TherapistPatientsService.list_clients(
            therapist=self.therapist,
            limit=10,
            offset=10,
        )
        self.assertEqual(len(first_page), 10)
        self.assertEqual(len(second_page), 2)
        self.assertGreaterEqual(
            first_page[0]["last_appointment_time"],
            first_page[1]["last_appointment_time"],
        )

    def test_list_clients_includes_required_schema_fields(self):
        client = self._create_client("schema")
        self._create_appointment(client=client, when=self.now)

        result = TherapistPatientsService.list_clients(therapist=self.therapist)
        self.assertEqual(len(result), 1)
        patient = result[0]
        self.assertIn("id", patient)
        self.assertIn("name", patient)
        self.assertIn("latest_appointment_status", patient)
        self.assertIn("active_status", patient)
        self.assertIn("last_appointment_time", patient)
        self.assertIn("total_appointments", patient)

    def test_active_status_logic_uses_30_days_window(self):
        active_client = self._create_client("active")
        inactive_client = self._create_client("inactive")
        self._create_appointment(client=active_client, when=self.now - timedelta(days=10))
        self._create_appointment(client=inactive_client, when=self.now - timedelta(days=40))

        result = TherapistPatientsService.list_clients(
            therapist=self.therapist,
            limit=10,
            offset=0,
        )
        by_id = {row["id"]: row for row in result}
        self.assertEqual(by_id[active_client.id]["active_status"], "active")
        self.assertEqual(by_id[inactive_client.id]["active_status"], "inactive")

    def test_client_detail_returns_latest_appointment_and_intake(self):
        client = self._create_client("detail")
        older = self._create_appointment(
            client=client,
            when=self.now - timedelta(days=10),
            status_value=Appointment.AppointmentStatus.SCHEDULED,
        )
        latest = self._create_appointment(
            client=client,
            when=self.now,
            status_value=Appointment.AppointmentStatus.COMPLETED,
        )
        IntakeForm.objects.create(
            appointment=latest,
            reasons=["stress"],
            other_reason="workload",
            description="Needs support",
            emotional_state="anxious",
            session_style="structured",
            consent=True,
        )

        data = TherapistPatientsService.client_detail(
            therapist=self.therapist,
            client_id=client.id,
        )
        self.assertEqual(data["id"], client.id)
        self.assertEqual(data["summary"]["total_appointments"], 2)
        self.assertEqual(data["latest_appointment"]["status"], Appointment.AppointmentStatus.COMPLETED)
        self.assertEqual(data["latest_appointment"]["scheduled_start"], latest.scheduled_start)
        self.assertIsNotNone(data["latest_intake_form"])
        self.assertEqual(data["latest_intake_form"]["reasons"], ["stress"])
        self.assertNotEqual(data["summary"]["first_appointment_date"], data["summary"]["last_appointment_date"])
        self.assertEqual(older.client_id, client.id)

    def test_client_detail_returns_null_intake_when_missing(self):
        client = self._create_client("no-intake")
        self._create_appointment(client=client, when=self.now)
        data = TherapistPatientsService.client_detail(
            therapist=self.therapist,
            client_id=client.id,
        )
        self.assertIsNone(data["latest_intake_form"])

    def test_client_detail_not_found_for_other_therapist(self):
        client = self._create_client("isolation")
        self._create_appointment(client=client, when=self.now)

        other_user = User.objects.create_user(
            email="othertherapist@test.com",
            name="Other Therapist",
            password="pass123",
            role=User.Role.THERAPIST,
        )
        other_therapist = TherapistProfile.objects.create(user=other_user)
        with self.assertRaises(NotFound):
            TherapistPatientsService.client_detail(
                therapist=other_therapist,
                client_id=client.id,
            )

    def test_empty_list_when_therapist_has_no_patients(self):
        result = TherapistPatientsService.list_clients(therapist=self.therapist)
        self.assertEqual(result, [])


class TherapistPatientsApiTests(APITestCase):
    def setUp(self):
        self.now = timezone.now().replace(minute=0, second=0, microsecond=0)
        self.therapist_user = User.objects.create_user(
            email="api.therapist@test.com",
            name="API Therapist",
            password="pass123",
            role=User.Role.THERAPIST,
        )
        self.therapist = TherapistProfile.objects.create(user=self.therapist_user)
        self._slot_index = 0
        self.client.force_authenticate(user=self.therapist_user)
        self.list_url = reverse("therapist-patients-list")

    def _create_client_with_appointment(self, suffix, when):
        user = User.objects.create_user(
            email=f"api.client{suffix}@test.com",
            name=f"API Client {suffix}",
            password="pass123",
            role=User.Role.CLIENT,
        )
        client_profile = Client.objects.create(user=user, emergency_contact_number="999")
        self._slot_index += 1
        slot = Slot.objects.create(
            therapist=self.therapist,
            start_time=when + timedelta(minutes=self._slot_index),
            duration=45,
            is_booked=True,
        )
        Appointment.objects.create(
            client=client_profile,
            therapist=self.therapist,
            slot=slot,
            scheduled_start=when,
            scheduled_end=when + timedelta(minutes=45),
            status=Appointment.AppointmentStatus.SCHEDULED,
        )
        return client_profile

    def test_list_api_default_limit_and_offset_contract(self):
        for i in range(12):
            self._create_client_with_appointment(str(i), self.now - timedelta(days=i))

        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["limit"], 10)
        self.assertEqual(response.data["offset"], 0)
        self.assertEqual(response.data["count"], 10)
        self.assertEqual(len(response.data["data"]), 10)

    def test_list_api_show_more_pagination(self):
        for i in range(15):
            self._create_client_with_appointment(f"more{i}", self.now - timedelta(days=i))

        response = self.client.get(f"{self.list_url}?limit=10&offset=10")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 5)
        self.assertEqual(len(response.data["data"]), 5)

    def test_list_api_invalid_pagination_params(self):
        response = self.client.get(f"{self.list_url}?limit=abc&offset=-1")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_detail_api_profile_payload(self):
        client_profile = self._create_client_with_appointment("detail", self.now)
        detail_url = reverse("therapist-patients-detail", kwargs={"id": client_profile.id})
        response = self.client.get(detail_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("summary", response.data)
        self.assertIn("latest_intake_form", response.data)
        self.assertIn("latest_appointment", response.data)