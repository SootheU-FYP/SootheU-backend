from __future__ import annotations

from datetime import timedelta
from decimal import Decimal

from django.db.models import Count, Sum, Value
from django.db.models import Q
from django.db.models.functions import Coalesce, TruncDay, TruncWeek, TruncMonth
from django.db.models.functions import TruncYear
from django.utils import timezone

from features.appointments.models import Appointment
from features.appointments.services import calculate_revenue_for_session
from features.therapists.models import TherapistProfile


class TherapistDashboardService:
    @staticmethod
    def visits_today(*, therapist: TherapistProfile) -> int:
        today = timezone.localdate()
        return (
            Appointment.objects.filter(
                therapist=therapist,
                appointment_datetime__date=today,
                status=Appointment.AppointmentStatus.SCHEDULED,
            ).count()
        )

    @staticmethod
    def patient_stats(*, therapist: TherapistProfile) -> dict:
        today = timezone.localdate()
        qs = Appointment.objects.filter(therapist=therapist)

        total_patients = qs.values("client_id").distinct().count()
        patients_seen_today = (
            qs.filter(
                appointment_datetime__date=today,
                status=Appointment.AppointmentStatus.COMPLETED,
            )
            .values("client_id")
            .distinct()
            .count()
        )
        upcoming_patients_today = (
            qs.filter(
                appointment_datetime__date=today,
                status=Appointment.AppointmentStatus.SCHEDULED,
            )
            .values("client_id")
            .distinct()
            .count()
        )

        return {
            "total_patients": total_patients,
            "patients_seen_today": patients_seen_today,
            "upcoming_patients_today": upcoming_patients_today,
        }

    @staticmethod
    def appointment_summary(*, therapist: TherapistProfile) -> dict:
        qs = Appointment.objects.filter(therapist=therapist)
        agg = qs.aggregate(
            scheduled=Count("id", filter=Q(status=Appointment.AppointmentStatus.SCHEDULED)),
            completed=Count("id", filter=Q(status=Appointment.AppointmentStatus.COMPLETED)),
            cancelled=Count("id", filter=Q(status=Appointment.AppointmentStatus.CANCELLED)),
        )
        return {k: int(v or 0) for k, v in agg.items()}

    @staticmethod
    def revenue(
        *, therapist: TherapistProfile, period: str = "weekly", points: int = 12
    ) -> list[dict]:
        """
        Revenue analytics using appointment fees.
        period: daily|weekly|monthly|yearly
        Week definition: ISO (TruncWeek uses Monday as start).
        """

        period = (period or "").lower()
        now = timezone.now()

        if period == "daily":
            trunc = TruncDay("appointment_datetime")
            start = now - timedelta(days=points)
        elif period == "monthly":
            trunc = TruncMonth("appointment_datetime")
            start = now - timedelta(days=points * 31)
        elif period == "yearly":
            trunc = TruncYear("appointment_datetime")
            start = now - timedelta(days=points * 366)
        else:
            # weekly default
            trunc = TruncWeek("appointment_datetime")
            start = now - timedelta(weeks=points)

        qs = (
            Appointment.objects.filter(
                therapist=therapist,
                appointment_datetime__gte=start,
                status__in=[
                    Appointment.AppointmentStatus.SCHEDULED,
                    Appointment.AppointmentStatus.COMPLETED,
                ],
            )
            .annotate(bucket=trunc)
            .values("bucket")
            .annotate(total_revenue=Coalesce(Sum("fee"), Value(Decimal("0.00"))))
            .order_by("bucket")
        )

        data: list[dict] = []
        for row in qs:
            total_fee = row["total_revenue"] or Decimal("0.00")
            breakdown = calculate_revenue_for_session(therapist, total_fee)
            data.append(
                {
                    "period": row["bucket"],
                    "total_revenue": total_fee,
                    "platform_share": breakdown.platform_share,
                    "therapist_share": breakdown.therapist_share,
                }
            )
        return data

