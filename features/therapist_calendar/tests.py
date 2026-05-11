# from datetime import timedelta
from django.urls import reverse
from django.utils import timezone
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status

from features.users.models import User
from features.therapists.models import TherapistProfile
from features.clients.models import Client
from features.appointments.models import Appointment
from features.slots.models import Slot   # IMPORTANT FIX 
from datetime import timedelta, date

class TherapistCalendarAPITestCase(TestCase):

    def setUp(self):

        self.client_api = APIClient()

        # -----------------------------
        # THERAPIST USER
        # -----------------------------
        self.therapist_user = User.objects.create_user(
            name="Therapist User",
            email="therapist@test.com",
            password="testpass123",
            role=User.Role.THERAPIST,
        )

        self.therapist = TherapistProfile.objects.create(
            user=self.therapist_user
        )

        # -----------------------------
        # OTHER THERAPIST
        # -----------------------------
        self.other_therapist_user = User.objects.create_user(
            name="Other Therapist",
            email="othertherapist@test.com",
            password="testpass123",
            role=User.Role.THERAPIST,
        )

        self.other_therapist = TherapistProfile.objects.create(
            user=self.other_therapist_user
        )

        # -----------------------------
        # CLIENT USER
        # -----------------------------
        self.client_user = User.objects.create_user(
            name="Client",
            email="client@test.com",
            password="testpass123",
            role=User.Role.CLIENT,
        )

        self.client_profile = Client.objects.create(
            user=self.client_user
        )

        # authenticate therapist
        self.client_api.force_authenticate(user=self.therapist_user)

    # =========================================================
    # HELPERS
    # =========================================================

    def create_appointment(
        self,
        *,
        therapist,
        scheduled_start,
        status_value="SCHEDULED",
    ):

        # FIX: create a slot because Appointment requires slot_id
        slot = Slot.objects.create(
            therapist=therapist,
            start_time=scheduled_start,
            # end_time=scheduled_start + timedelta(minutes=60),
            duration=60
        )

        return Appointment.objects.create(
            therapist=therapist,
            client=self.client_profile,
            slot=slot,  
            scheduled_start=scheduled_start,
            scheduled_end=scheduled_start + timedelta(minutes=60),
            status=status_value,
        )

    # =========================================================
    # MONTHLY AGGREGATION TESTS
    # =========================================================

    def test_monthly_aggregation_success(self):

        dt = timezone.now()

        self.create_appointment(
            therapist=self.therapist,
            scheduled_start=dt,
        )

        url = reverse("therapist-calendar-month")

        response = self.client_api.get(
            url,
            {"year": dt.year, "month": dt.month},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("data", response.data)
        self.assertEqual(len(response.data["data"]), 1)
        self.assertEqual(response.data["data"][0]["count"], 1)

    def test_monthly_aggregation_multiple_same_day(self):

        dt = timezone.now()

        self.create_appointment(
            therapist=self.therapist,
            scheduled_start=dt,
        )

        self.create_appointment(
            therapist=self.therapist,
            scheduled_start=dt + timedelta(hours=2),
        )

        url = reverse("therapist-calendar-month")

        response = self.client_api.get(
            url,
            {"year": dt.year, "month": dt.month},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"][0]["count"], 2)

    def test_monthly_aggregation_excludes_other_therapists(self):

        dt = timezone.now()

        self.create_appointment(
            therapist=self.other_therapist,
            scheduled_start=dt,
        )

        url = reverse("therapist-calendar-month")

        response = self.client_api.get(
            url,
            {"year": dt.year, "month": dt.month},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"], [])

    def test_monthly_aggregation_invalid_month(self):

        url = reverse("therapist-calendar-month")

        response = self.client_api.get(
            url,
            {"year": 2026, "month": 15},
        )

        self.assertEqual(response.status_code, 400)

    def test_monthly_aggregation_missing_params(self):

        url = reverse("therapist-calendar-month")

        response = self.client_api.get(url)

        self.assertEqual(response.status_code, 400)

    def test_monthly_aggregation_empty(self):

        now = timezone.now()

        url = reverse("therapist-calendar-month")

        response = self.client_api.get(
            url,
            {"year": now.year, "month": now.month},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"], [])

    # =========================================================
    # DATE APPOINTMENTS TESTS
    # =========================================================

    def test_appointments_for_date_success(self):

        dt = timezone.now()

        appointment = self.create_appointment(
            therapist=self.therapist,
            scheduled_start=dt,
        )

        url = reverse(
            "therapist-calendar-date",
            kwargs={"date_str": dt.date().isoformat()},
        )

        response = self.client_api.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["data"]), 1)
        self.assertEqual(response.data["data"][0]["id"], appointment.id)

    def test_appointments_for_date_ordering(self):

        dt = timezone.now()

        self.create_appointment(
            therapist=self.therapist,
            scheduled_start=dt + timedelta(hours=3),
        )

        first = self.create_appointment(
            therapist=self.therapist,
            scheduled_start=dt,
        )

        url = reverse(
            "therapist-calendar-date",
            kwargs={"date_str": dt.date().isoformat()},
        )

        response = self.client_api.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"][0]["id"], first.id)

    def test_appointments_for_date_excludes_other_therapists(self):

        dt = timezone.now()

        self.create_appointment(
            therapist=self.other_therapist,
            scheduled_start=dt,
        )

        url = reverse(
            "therapist-calendar-date",
            kwargs={"date_str": dt.date().isoformat()},
        )

        response = self.client_api.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"], [])

    def test_appointments_for_date_invalid_date(self):

        url = reverse(
            "therapist-calendar-date",
            kwargs={"date_str": "invalid-date"},
        )

        response = self.client_api.get(url)

        self.assertEqual(response.status_code, 400)

    def test_appointments_for_date_empty(self):

        url = reverse(
            "therapist-calendar-date",
            kwargs={"date_str": "2026-05-09"},
        )

        response = self.client_api.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"], [])

    # =========================================================
    # AUTH TEST
    # =========================================================

    def test_unauthenticated_access_denied(self):

        self.client_api.force_authenticate(user=None)

        url = reverse("therapist-calendar-month")

        response = self.client_api.get(
            url,
            {"year": 2026, "month": 5},
        )

        self.assertEqual(response.status_code, 401)

    # =========================================================
    # EDGE CASE TESTS
    # =========================================================

    def test_cross_month_boundary(self):

        dt = timezone.make_aware(
            timezone.datetime(2026, 5, 31, 23, 30)
        )

        self.create_appointment(
            therapist=self.therapist,
            scheduled_start=dt,
        )

        url = reverse("therapist-calendar-month")

        response = self.client_api.get(
            url,
            {"year": 2026, "month": 5},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["data"]), 1)

    def test_end_time_calculation(self):

        dt = timezone.now()

        self.create_appointment(
            therapist=self.therapist,
            scheduled_start=dt,
        )

        url = reverse(
            "therapist-calendar-date",
            kwargs={"date_str": dt.date().isoformat()},
        )

        response = self.client_api.get(url)

        item = response.data["data"][0]

        self.assertIn("end_time", item)

    def test_status_present_in_response(self):

        dt = timezone.now()

        self.create_appointment(
            therapist=self.therapist,
            scheduled_start=dt,
            status_value="COMPLETED",
        )

        url = reverse(
            "therapist-calendar-date",
            kwargs={"date_str": dt.date().isoformat()},
        )

        response = self.client_api.get(url)

        item = response.data["data"][0]

        self.assertEqual(item["status"], "COMPLETED")