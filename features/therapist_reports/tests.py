from datetime import timedelta
from decimal import Decimal

from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from features.appointment_sessions.models import AppointmentSession
from features.appointments.models import Appointment
from features.clients.models import Client
from features.payments.models import Payment
from features.slots.models import Slot
from features.therapist_reports.services import TherapistReportsService
from features.therapists.models import TherapistProfile
from features.users.models import User


class TherapistReportsServiceTestCase(TestCase):
    def setUp(self):
        cache.clear()
        self.now = timezone.now().replace(minute=0, second=0, microsecond=0)
        therapist_user = User.objects.create_user(
            name="Therapist",
            email="therapist@test.com",
            password="pass123",
            role=User.Role.THERAPIST,
        )
        self.therapist = TherapistProfile.objects.create(user=therapist_user)
        self._slot_counter = 0
        self._client_counter = 0

    def _create_client(self, *, suffix):
        user = User.objects.create_user(
            name=f"Client {suffix}",
            email=f"client{suffix}@test.com",
            password="pass123",
            role=User.Role.CLIENT,
        )
        return Client.objects.create(user=user, emergency_contact_number="123")

    def _create_appointment(
        self,
        *,
        client,
        when,
        status=Appointment.AppointmentStatus.SCHEDULED,
    ):
        self._slot_counter += 1
        slot = Slot.objects.create(
            therapist=self.therapist,
            start_time=when + timedelta(minutes=self._slot_counter),
            duration=45,
            is_booked=True,
        )
        return Appointment.objects.create(
            client=client,
            therapist=self.therapist,
            slot=slot,
            scheduled_start=when,
            scheduled_end=when + timedelta(minutes=45),
            status=status,
        )

    def _seed_linear_data(self):
        client1 = self._create_client(suffix="a")
        client2 = self._create_client(suffix="b")

        previous = self._create_appointment(client=client1, when=self.now - timedelta(days=7))
        current = self._create_appointment(client=client1, when=self.now)
        self._create_appointment(
            client=client2,
            when=self.now,
            status=Appointment.AppointmentStatus.CANCELLED,
        )
        self._create_appointment(
            client=client2,
            when=self.now,
            status=Appointment.AppointmentStatus.NO_SHOW,
        )

        AppointmentSession.objects.create(
            appointment=current,
            session_url="https://session/1",
            scheduled_start=current.scheduled_start,
            scheduled_end=current.scheduled_end,
            status=AppointmentSession.SessionStatus.COMPLETED,
        )
        AppointmentSession.objects.create(
            appointment=previous,
            session_url="https://session/2",
            scheduled_start=previous.scheduled_start,
            scheduled_end=previous.scheduled_end,
            status=AppointmentSession.SessionStatus.CANCELLED,
        )

        Payment.objects.create(
            appointment=current,
            client=client1,
            stripe_payment_intent_id="pi_ok",
            amount=Decimal("120.00"),
            status=Payment.Status.SUCCEEDED,
        )
        Payment.objects.create(
            appointment=current,
            client=client1,
            stripe_payment_intent_id="pi_fail",
            amount=Decimal("999.00"),
            status=Payment.Status.FAILED,
        )

    def test_time_grouping_day_week_month_year(self):
        client = self._create_client(suffix="group")
        for offset in (0, 10, 40, 370):
            self._create_appointment(client=client, when=self.now - timedelta(days=offset))

        for group_by, points in (("day", 5), ("week", 5), ("month", 5), ("year", 2)):
            result = TherapistReportsService.report(
                therapist=self.therapist,
                group_by=group_by,
                points=points,
            )
            self.assertEqual(len(result["points"]), points)

    def test_revenue_includes_only_succeeded_payments(self):
        self._seed_linear_data()
        result = TherapistReportsService.report(
            therapist=self.therapist,
            group_by="day",
            points=2,
        )
        latest = result["points"][-1]
        self.assertEqual(latest["revenue"], Decimal("120.00"))

    def test_revenue_zero_when_no_payments(self):
        client = self._create_client(suffix="nopay")
        self._create_appointment(client=client, when=self.now)
        result = TherapistReportsService.report(
            therapist=self.therapist,
            group_by="day",
            points=1,
        )
        self.assertEqual(result["points"][0]["revenue"], Decimal("0.00"))

    def test_patient_segmentation_new_returning_and_inactive(self):
        new_client = self._create_client(suffix="new")
        returning_client = self._create_client(suffix="returning")
        inactive_client = self._create_client(suffix="inactive")

        self._create_appointment(client=returning_client, when=self.now - timedelta(days=10))
        self._create_appointment(client=returning_client, when=self.now)
        self._create_appointment(client=new_client, when=self.now)
        self._create_appointment(client=inactive_client, when=self.now - timedelta(days=90))

        result = TherapistReportsService.report(
            therapist=self.therapist,
            group_by="day",
            points=1,
            inactivity_days=60,
        )
        point = result["points"][0]
        self.assertEqual(point["new_patients"], 1)
        self.assertEqual(point["returning_patients"], 1)
        self.assertEqual(point["inactive_patients"], 1)

    def test_growth_metrics_positive_negative_and_zero_previous(self):
        client = self._create_client(suffix="growth")
        older = self._create_appointment(client=client, when=self.now - timedelta(days=1))
        current = self._create_appointment(client=client, when=self.now)
        self._create_appointment(client=client, when=self.now)

        Payment.objects.create(
            appointment=older,
            client=client,
            stripe_payment_intent_id="pi_old",
            amount=Decimal("100.00"),
            status=Payment.Status.SUCCEEDED,
        )
        Payment.objects.create(
            appointment=current,
            client=client,
            stripe_payment_intent_id="pi_new",
            amount=Decimal("50.00"),
            status=Payment.Status.SUCCEEDED,
        )

        result = TherapistReportsService.report(
            therapist=self.therapist,
            group_by="day",
            points=2,
        )
        previous, latest = result["points"]
        self.assertEqual(previous["appointments_growth_pct"], 0.0)
        self.assertGreater(latest["appointments_growth_pct"], 0.0)
        self.assertLess(latest["revenue_growth_pct"], 0.0)

    def test_session_metrics_counts_completed_and_excludes_cancelled(self):
        client = self._create_client(suffix="sessions")
        appointment = self._create_appointment(client=client, when=self.now)
        cancelled_appointment = self._create_appointment(client=client, when=self.now)

        AppointmentSession.objects.create(
            appointment=appointment,
            session_url="https://session/completed",
            scheduled_start=appointment.scheduled_start,
            scheduled_end=appointment.scheduled_end,
            status=AppointmentSession.SessionStatus.COMPLETED,
        )
        AppointmentSession.objects.create(
            appointment=cancelled_appointment,
            session_url="https://session/cancelled",
            scheduled_start=cancelled_appointment.scheduled_start,
            scheduled_end=cancelled_appointment.scheduled_end,
            status=AppointmentSession.SessionStatus.CANCELLED,
        )

        result = TherapistReportsService.report(
            therapist=self.therapist,
            group_by="day",
            points=1,
        )
        point = result["points"][0]
        self.assertEqual(point["completed_sessions"], 1)
        self.assertEqual(point["completion_rate"], 50.0)

    def test_edge_cases_empty_dataset_do_not_crash(self):
        result = TherapistReportsService.report(
            therapist=self.therapist,
            group_by="week",
            points=4,
        )
        self.assertEqual(len(result["points"]), 4)
        self.assertEqual(result["kpis"]["total_revenue"], Decimal("0.00"))
        self.assertEqual(result["kpis"]["total_appointments"], 0)

    def test_cache_hit_and_key_correctness(self):
        client = self._create_client(suffix="cache")
        self._create_appointment(client=client, when=self.now)

        result = TherapistReportsService.report(
            therapist=self.therapist,
            group_by="week",
            points=2,
        )
        cached = cache.get(f"therapist:{self.therapist.id}:reports:week:2")
        self.assertEqual(result, cached)

        changed_key_result = TherapistReportsService.report(
            therapist=self.therapist,
            group_by="week",
            points=3,
        )
        self.assertNotEqual(len(result["points"]), len(changed_key_result["points"]))


class ReportsApiTestCase(APITestCase):
    def setUp(self):
        cache.clear()
        therapist_user = User.objects.create_user(
            name="Therapist API",
            email="therapist.api@test.com",
            password="pass123",
            role=User.Role.THERAPIST,
        )
        self.therapist = TherapistProfile.objects.create(user=therapist_user)
        self.client.force_authenticate(user=therapist_user)
        self.url = reverse("therapist-reports")

    def test_get_reports_api_shape(self):
        response = self.client.get(f"{self.url}?group_by=week&points=2")
        self.assertEqual(response.status_code, 200)
        self.assertIn("points", response.data)
        self.assertIn("kpis", response.data)
        self.assertIn("graphs", response.data)