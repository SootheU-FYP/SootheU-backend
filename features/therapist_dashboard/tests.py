from datetime import timedelta, datetime
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from django.utils.timezone import make_aware
from rest_framework.test import APIClient

from features.users.models import User
from features.therapists.models import TherapistProfile
from features.clients.models import Client
from features.appointments.models import Appointment
from features.slots.models import Slot


class TherapistDashboardTests(TestCase):

    def setUp(self):
        self.client_api = APIClient()

        # -------------------------
        # THERAPIST
        # -------------------------
        self.therapist_user = User.objects.create_user(
            name="Therapist",
            email="therapist@test.com",
            password="testpass123",
            role=User.Role.THERAPIST,
        )

        self.therapist = TherapistProfile.objects.create(
            user=self.therapist_user
        )

        # -------------------------
        # CLIENT
        # -------------------------
        self.client_user = User.objects.create_user(
            name="Client",
            email="client@test.com",
            password="testpass123",
            role=User.Role.CLIENT,
        )

        self.client = Client.objects.create(
            user=self.client_user
        )

        self.client_api.force_authenticate(user=self.therapist_user)

    # ======================================================
    # HELPER
    # ======================================================
    def create_appointment(self, *, start_time, status="SCHEDULED"):

        slot = Slot.objects.create(
            therapist=self.therapist,
            start_time=start_time,
            duration=60
        )

        return Appointment.objects.create(
            therapist=self.therapist,
            client=self.client,
            slot=slot,
            scheduled_start=start_time,
            scheduled_end=start_time + timedelta(minutes=60),
            status=status,
        )

    # ======================================================
    # TESTS
    # ======================================================

    def test_dashboard_success(self):
        url = reverse("therapist-dashboard")
        response = self.client_api.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertIn("upcoming_today", response.data)
        self.assertIn("stats", response.data)
        self.assertIn("today_revenue", response.data["stats"])

    # -------------------------
    # FIXED TEST 1
    # -------------------------
    def test_dashboard_with_appointments(self):
        base = make_aware(datetime(2030, 1, 1, 10, 0, 0))

        # MUST be future AND today AND valid status
        appointment_time = base + timedelta(minutes=10)

        self.create_appointment(
            start_time=appointment_time,
            status="SCHEDULED"
        )

        url = reverse("therapist-dashboard")
        response = self.client_api.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["upcoming_today"]), 1)

    # -------------------------
    # FIXED TEST 2
    # -------------------------
    def test_dashboard_only_today_filter(self):
        base = make_aware(datetime(2030, 1, 1, 10, 0, 0))

        past = base - timedelta(days=2)
        future_today = base + timedelta(minutes=10)

        # should be excluded (not today)
        self.create_appointment(start_time=past)

        # should be included
        self.create_appointment(
            start_time=future_today,
            status="SCHEDULED"
        )

        url = reverse("therapist-dashboard")
        response = self.client_api.get(url)

        self.assertEqual(response.status_code, 200)

        self.assertEqual(len(response.data["upcoming_today"]), 1)

    def test_dashboard_excludes_other_therapist(self):
        other_user = User.objects.create_user(
            name="Other",
            email="other@test.com",
            password="testpass123",
            role=User.Role.THERAPIST,
        )

        other_therapist = TherapistProfile.objects.create(user=other_user)

        now = make_aware(datetime(2030, 1, 1, 10, 0, 0))

        slot = Slot.objects.create(
            therapist=other_therapist,
            start_time=now,
            duration=60
        )

        Appointment.objects.create(
            therapist=other_therapist,
            client=self.client,
            slot=slot,
            scheduled_start=now,
            scheduled_end=now + timedelta(minutes=60),
            status="SCHEDULED",
        )

        url = reverse("therapist-dashboard")
        response = self.client_api.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["upcoming_today"], [])

    def test_dashboard_empty_state(self):
        url = reverse("therapist-dashboard")

        response = self.client_api.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["upcoming_today"], [])
        self.assertEqual(float(response.data["stats"]["today_revenue"]), 0.0)

    def test_dashboard_unauthenticated(self):
        self.client_api.force_authenticate(user=None)

        url = reverse("therapist-dashboard")
        response = self.client_api.get(url)

        self.assertEqual(response.status_code, 401)