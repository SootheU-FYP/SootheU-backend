from django.test import TestCase
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal

from features.therapists.models import TherapistProfile
from features.appointments.models import Appointment
from features.intake_forms.models import IntakeForm
from features.users.models import User
from features.therapist_reports.services import TherapistReportsService

# BASE SETUP
class TherapistReportsTestCase(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            name="Therapist",
            email="therapist@test.com",
            password="pass123",
            role="THERAPIST"
        )

        self.therapist = TherapistProfile.objects.create(user=self.user)

# TEST: EMPTY DATA
    def test_report_with_no_data(self):
        result = TherapistReportsService.report(
            therapist=self.therapist,
            group_by="week",
            points=5
        )

        self.assertEqual(result, [])

# TEST: BASIC APPOINTMENT AGGREGATION
    def test_report_with_appointments(self):
        now = timezone.now()

        Appointment.objects.create(
            therapist=self.therapist,
            client=None,  # adjust if required
            slot_id=None,  # adjust if required
            appointment_datetime=now - timedelta(days=2),
            scheduled_start=now,
            scheduled_end=now + timedelta(minutes=30),
            status=Appointment.AppointmentStatus.COMPLETED,
            fee=Decimal("1000.00"),
        )

        result = TherapistReportsService.report(
            therapist=self.therapist,
            group_by="day",
            points=5
        )

        self.assertTrue(len(result) >= 1)

        row = result[0]
        self.assertIn("appointments", row)
        self.assertIn("completed", row)
        self.assertIn("revenue", row)

# TEST: COMPLETION RATE CALCULATION
    def test_completion_rate_calculation(self):
        now = timezone.now()

        Appointment.objects.create(
            therapist=self.therapist,
            appointment_datetime=now,
            scheduled_start=now,
            scheduled_end=now + timedelta(minutes=30),
            status=Appointment.AppointmentStatus.COMPLETED,
        )

        Appointment.objects.create(
            therapist=self.therapist,
            appointment_datetime=now,
            scheduled_start=now,
            scheduled_end=now + timedelta(minutes=30),
            status=Appointment.AppointmentStatus.CANCELLED,
        )

        result = TherapistReportsService.report(
            therapist=self.therapist,
            group_by="day",
            points=1
        )

        self.assertEqual(len(result), 1)

        self.assertEqual(result[0]["completion_rate"], 0.5)

# TEST: INVALID GROUP_BY
    def test_invalid_group_by(self):
        with self.assertRaises(Exception):
            TherapistReportsService.report(
                therapist=self.therapist,
                group_by="invalid",
                points=5
            )

# TEST: INTAKE FORM COUNT
    def test_intake_forms_count(self):
        now = timezone.now()

        appt = Appointment.objects.create(
            therapist=self.therapist,
            appointment_datetime=now,
            scheduled_start=now,
            scheduled_end=now + timedelta(minutes=30),
            status=Appointment.AppointmentStatus.COMPLETED,
        )

        IntakeForm.objects.create(appointment=appt)
        IntakeForm.objects.create(appointment=appt)

        result = TherapistReportsService.report(
            therapist=self.therapist,
            group_by="day",
            points=1
        )

        self.assertEqual(result[0]["intakes_submitted"], 2)

# TEST: CACHE WORKING (IMPORTANT)
    def test_cache_behavior(self):
        result1 = TherapistReportsService.report(
            therapist=self.therapist,
            group_by="week",
            points=5
        )

        result2 = TherapistReportsService.report(
            therapist=self.therapist,
            group_by="week",
            points=5
        )

        self.assertEqual(result1, result2)


# API TEST
from rest_framework.test import APITestCase
from django.urls import reverse

class ReportsAPITest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            name="Therapist",
            email="t@test.com",
            password="pass123",
            role="THERAPIST"
        )

        self.therapist = TherapistProfile.objects.create(user=self.user)

        self.client.force_authenticate(user=self.user)

        self.url = reverse("therapist-reports")

    def test_get_reports_api(self):
        response = self.client.get(self.url + "?group_by=week&points=5")

        self.assertEqual(response.status_code, 200)
        self.assertIn("data", response.data)
        self.assertIn("group_by", response.data)