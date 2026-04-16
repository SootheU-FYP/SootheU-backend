from __future__ import annotations

from datetime import datetime, timedelta

from django.core.cache import cache
from django.db.models import Count
from django.db.models.functions import TruncDay
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from features.appointments.models import Appointment
from features.therapists.models import TherapistProfile


class TherapistCalendarService:
    @staticmethod
    def monthly_aggregation(*, therapist: TherapistProfile, year: int, month: int):
        """
            monthly_aggregation -> appointment counts per day for a month
                Returns how many appointments a therapist has on each day of a given month.
                    therapist: TherapistProfile
                    year: int
                    month: int
                By Validating month, Creating date range covering the whole month
                fetches all appointments for that therapist within the month
                Count per day and Format output
        """
        if month < 1 or month > 12:
            raise ValidationError("month must be 1-12")

        start = datetime(year, month, 1, tzinfo=timezone.get_current_timezone())
        if month == 12:
            end = datetime(year + 1, 1, 1, tzinfo=timezone.get_current_timezone())
        else:
            end = datetime(year, month + 1, 1, tzinfo=timezone.get_current_timezone())

        cache_key = f"therapist:{therapist.id}:calendar:month:{year}-{month:02d}"
        cached = cache.get(cache_key)
        if cached is not None:
            return cached

        qs = (
            Appointment.objects.filter(
                therapist=therapist,
                appointment_datetime__gte=start,
                appointment_datetime__lt=end,
            )
            .annotate(day=TruncDay("appointment_datetime"))
            .values("day")
            .annotate(count=Count("id"))
            .order_by("day")
        )
        data = [{"day": row["day"].date(), "count": row["count"]} for row in qs]
        cache.set(cache_key, data, 300)
        return data

    @staticmethod
    def appointments_for_date(*, therapist: TherapistProfile, date_obj):
        """
            appointments_for_date() -> Returns detailed appointments for a specific day
                captures the whole day
                Gets all appointments that day
                prevents N+1 queries by fetching related objects in one query
                calculate end time
        """
        start = timezone.make_aware(
            datetime(date_obj.year, date_obj.month, date_obj.day, 0, 0, 0)
        )
        end = start + timedelta(days=1)

        qs = (
            Appointment.objects.filter(
                therapist=therapist,
                appointment_datetime__gte=start,
                appointment_datetime__lt=end,
            )
            .select_related("client")
            .select_related("intake_form")
            .order_by("appointment_datetime")
        )

        out = []
        for appt in qs:
            client_name = " ".join(
                p for p in [appt.client.first_name, appt.client.last_name] if p
            ).strip() or appt.client.email

            issues_preview = ""
            intake = getattr(appt, "intake_form", None)
            if intake and intake.description:
                issues_preview = intake.description[:120]
            elif intake and intake.reasons:
                issues_preview = ", ".join(intake.reasons)[:120]

            end_time = appt.appointment_datetime + timedelta(
                minutes=appt.duration_minutes
            )

            out.append(
                {
                    "id": appt.id,
                    "client_name": client_name,
                    "issues_preview": issues_preview,
                    "fee_submitted": bool(appt.fee and appt.fee > 0),
                    "start_time": appt.appointment_datetime,
                    "end_time": end_time,
                    "status": appt.status,
                }
            )
        return out

