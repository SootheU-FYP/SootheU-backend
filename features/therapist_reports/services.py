# from __future__ import annotations

# from datetime import timedelta
# from decimal import Decimal

# from django.core.cache import cache
# from django.db.models import Count, Sum, Value, Q
# from django.db.models.functions import (
#     Coalesce,
#     TruncDay,
#     TruncWeek,
#     TruncMonth,
#     TruncYear,
# )
# from django.utils import timezone
# from rest_framework.exceptions import ValidationError

# from features.appointments.models import Appointment
# from features.intake_forms.models import IntakeForm
# from features.therapists.models import TherapistProfile


# class TherapistReportsService:
#     @staticmethod
#     def report(*, therapist: TherapistProfile, group_by: str = "week", points: int = 12):
#         group_by = (group_by or "week").lower()
#         now = timezone.now()

#         cache_key = f"therapist:{therapist.id}:reports:{group_by}:{points}"
#         cached = cache.get(cache_key)
#         if cached is not None:
#             return cached

#         if group_by == "day":
#             trunc = TruncDay("appointment_datetime")
#             intake_trunc = TruncDay("appointment__appointment_datetime")
#             start = now - timedelta(days=points)
#         elif group_by == "month":
#             trunc = TruncMonth("appointment_datetime")
#             intake_trunc = TruncMonth("appointment__appointment_datetime")
#             start = now - timedelta(days=points * 31)
#         elif group_by == "year":
#             trunc = TruncYear("appointment_datetime")
#             intake_trunc = TruncYear("appointment__appointment_datetime")
#             start = now - timedelta(days=points * 366)
#         elif group_by == "week":
#             trunc = TruncWeek("appointment_datetime")  # ISO week (Mon start)
#             intake_trunc = TruncWeek("appointment__scheduled_start")
#             start = now - timedelta(weeks=points)
#         else:
#             raise ValidationError("group_by must be one of: day, week, month, year")

#         appt_qs = Appointment.objects.filter(
#             therapist=therapist,
#             scheduled_start__gte=start,
#         ).annotate(period=trunc)

#         appt_agg = (
#             appt_qs.values("period")
#             .annotate(
#                 revenue=Coalesce(Sum("fee"), Value(Decimal("0.00"))),
#                 appointments=Count("id"),
#                 completed=Count(
#                     "id",
#                     filter=Q(status=Appointment.AppointmentStatus.COMPLETED),
#                 ),
#                 cancelled=Count(
#                     "id",
#                     filter=Q(status=Appointment.AppointmentStatus.CANCELLED),
#                 ),
#                 high_priority=Count("id", filter=Q(priority=3)),
#                 medium_priority=Count("id", filter=Q(priority=2)),
#                 low_priority=Count("id", filter=Q(priority=1)),
#             )
#             .order_by("period")
#         )

#         # Intake forms aggregated by appointment period
#         intake_qs = IntakeForm.objects.filter(
#             appointment__therapist=therapist,
#             appointment__appointment_datetime__gte=start,
#         ).annotate(period=intake_trunc)

#         intake_agg = (
#             intake_qs.values("period")
#             .annotate(intakes_submitted=Count("id"))
#             .order_by("period")
#         )
#         intake_by_period = {row["period"]: row["intakes_submitted"] for row in intake_agg}

#         out = []
#         for row in appt_agg:
#             appointments = int(row["appointments"] or 0)
#             completed = int(row["completed"] or 0)
#             completion_rate = (completed / appointments) if appointments else 0.0
#             out.append(
#                 {
#                     "period": row["period"],
#                     "revenue": row["revenue"] or Decimal("0.00"),
#                     "appointments": appointments,
#                     "completed": completed,
#                     "cancelled": int(row["cancelled"] or 0),
#                     "completion_rate": completion_rate,
#                     "high_priority": int(row["high_priority"] or 0),
#                     "medium_priority": int(row["medium_priority"] or 0),
#                     "low_priority": int(row["low_priority"] or 0),
#                     "intakes_submitted": int(intake_by_period.get(row["period"], 0)),
#                 }
#             )

#         cache.set(cache_key, out, 600)
#         return out

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal

from django.core.cache import cache
from django.db.models import Count, Max, Min, Q, Sum
from django.db.models.functions import Coalesce, TruncDay, TruncMonth, TruncWeek, TruncYear
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from features.appointment_sessions.models import AppointmentSession
from features.appointments.models import Appointment
from features.payments.models import Payment
from features.therapists.models import TherapistProfile


class TherapistReportsService:
    CACHE_TTL_SECONDS = 600

    @classmethod
    def report(
        cls,
        *,
        therapist: TherapistProfile,
        group_by: str = "week",
        points: int = 12,
        inactivity_days: int = 60,
    ) -> dict:
        group_by = (group_by or "week").lower()
        if group_by not in {"day", "week", "month", "year"}:
            raise ValidationError("group_by must be one of: day, week, month, year")
        if points < 1:
            raise ValidationError("points must be >= 1")

        cache_key = f"therapist:{therapist.id}:reports:{group_by}:{points}"
        cached = cache.get(cache_key)
        if cached is not None:
            return cached

        now = timezone.now()
        periods = cls._build_periods(now=now, group_by=group_by, points=points)
        period_start = periods[0]
        period_end = cls._next_period_start(periods[-1], group_by)
        trunc_fn = cls._trunc_for_group(group_by)

        rows_by_period = {
            period: {
                "period": period,
                "appointments": 0,
                "cancelled_appointments": 0,
                "no_show_appointments": 0,
                "revenue": Decimal("0.00"),
                "completed_sessions": 0,
                "completion_rate": 0.0,
                "new_patients": 0,
                "returning_patients": 0,
                "inactive_patients": 0,
                "appointments_growth_pct": 0.0,
                "revenue_growth_pct": 0.0,
                "patients_growth_pct": 0.0,
                "_active_patients": 0,
            }
            for period in periods
        }

        appointment_agg = (
            Appointment.objects.filter(
                therapist=therapist,
                scheduled_start__gte=period_start,
                scheduled_start__lt=period_end,
            )
            .annotate(period=trunc_fn("scheduled_start"))
            .values("period")
            .annotate(
                appointments=Count("id"),
                cancelled_appointments=Count(
                    "id", filter=Q(status=Appointment.AppointmentStatus.CANCELLED)
                ),
                no_show_appointments=Count(
                    "id", filter=Q(status=Appointment.AppointmentStatus.NO_SHOW)
                ),
                active_patients=Count("client__user_id", distinct=True),
            )
            .order_by("period")
        )
        for row in appointment_agg:
            period = row["period"]
            if period not in rows_by_period:
                continue
            rows_by_period[period]["appointments"] = int(row["appointments"] or 0)
            rows_by_period[period]["cancelled_appointments"] = int(
                row["cancelled_appointments"] or 0
            )
            rows_by_period[period]["no_show_appointments"] = int(
                row["no_show_appointments"] or 0
            )
            rows_by_period[period]["_active_patients"] = int(row["active_patients"] or 0)

        revenue_by_period = cls._get_revenue(
            therapist=therapist,
            trunc_fn=trunc_fn,
            start=period_start,
            end=period_end,
        )
        for period, revenue in revenue_by_period.items():
            if period in rows_by_period:
                rows_by_period[period]["revenue"] = revenue

        session_by_period = cls._get_session_metrics(
            therapist=therapist,
            trunc_fn=trunc_fn,
            start=period_start,
            end=period_end,
        )
        for period, completed_sessions in session_by_period.items():
            if period in rows_by_period:
                rows_by_period[period]["completed_sessions"] = completed_sessions

        cohorts_by_period = cls._get_patient_cohorts(
            therapist=therapist,
            periods=periods,
            group_by=group_by,
            inactivity_days=inactivity_days,
        )
        for period, cohort_data in cohorts_by_period.items():
            if period in rows_by_period:
                rows_by_period[period].update(cohort_data)

        points_data = [rows_by_period[period] for period in periods]
        for idx, current in enumerate(points_data):
            appointments = current["appointments"]
            completed_sessions = current["completed_sessions"]
            current["completion_rate"] = (
                (completed_sessions / appointments) * 100.0 if appointments else 0.0
            )

            if idx == 0:
                current.pop("_active_patients", None)
                continue

            previous = points_data[idx - 1]
            current["appointments_growth_pct"] = cls._calculate_growth(
                current=appointments,
                previous=previous["appointments"],
            )
            current["revenue_growth_pct"] = cls._calculate_growth(
                current=current["revenue"],
                previous=previous["revenue"],
            )
            current["patients_growth_pct"] = cls._calculate_growth(
                current=current["_active_patients"],
                previous=previous.get("_active_patients", 0),
            )
            current.pop("_active_patients", None)

        if points_data:
            points_data[0]["appointments_growth_pct"] = 0.0
            points_data[0]["revenue_growth_pct"] = 0.0
            points_data[0]["patients_growth_pct"] = 0.0

        response = {
            "group_by": group_by,
            "points": points_data,
            "kpis": cls._build_kpis(points_data),
            "graphs": cls._build_graphs(points_data),
        }
        cache.set(cache_key, response, cls.CACHE_TTL_SECONDS)
        return response

    @staticmethod
    def _get_revenue(*, therapist, trunc_fn, start, end) -> dict:
        revenue_rows = (
            Payment.objects.filter(
                appointment__therapist=therapist,
                appointment__scheduled_start__gte=start,
                appointment__scheduled_start__lt=end,
                status=Payment.Status.SUCCEEDED,
            )
            .annotate(period=trunc_fn("appointment__scheduled_start"))
            .values("period")
            .annotate(revenue=Coalesce(Sum("amount"), Decimal("0.00")))
            .order_by("period")
        )
        return {row["period"]: row["revenue"] or Decimal("0.00") for row in revenue_rows}

    @staticmethod
    def _get_session_metrics(*, therapist, trunc_fn, start, end) -> dict:
        session_rows = (
            AppointmentSession.objects.filter(
                appointment__therapist=therapist,
                appointment__scheduled_start__gte=start,
                appointment__scheduled_start__lt=end,
                status=AppointmentSession.SessionStatus.COMPLETED,
            )
            .annotate(period=trunc_fn("appointment__scheduled_start"))
            .values("period")
            .annotate(completed_sessions=Count("id"))
            .order_by("period")
        )
        return {
            row["period"]: int(row["completed_sessions"] or 0)
            for row in session_rows
        }

    @classmethod
    def _get_patient_cohorts(cls, *, therapist, periods, group_by, inactivity_days) -> dict:
        period_ranges = [
            (period, cls._next_period_start(period, group_by))
            for period in periods
        ]
        if not period_ranges:
            return {}

        first_period_start = period_ranges[0][0]
        last_period_end = period_ranges[-1][1]

        historical = (
            Appointment.objects.filter(
                therapist=therapist,
                scheduled_start__lt=last_period_end,
            )
            .values("client__user_id")
            .annotate(
                first_appointment=Min("scheduled_start"),
                last_appointment=Max("scheduled_start"),
            )
        )
        first_by_patient = {}
        last_by_patient = {}
        for row in historical:
            patient_id = row["client__user_id"]
            first_by_patient[patient_id] = row["first_appointment"]
            last_by_patient[patient_id] = row["last_appointment"]

        active_rows = (
            Appointment.objects.filter(
                therapist=therapist,
                scheduled_start__gte=first_period_start,
                scheduled_start__lt=last_period_end,
            )
            .annotate(period=cls._trunc_for_group(group_by)("scheduled_start"))
            .values("period", "client__user_id")
            .distinct()
        )
        active_by_period = {period: set() for period in periods}
        for row in active_rows:
            period = row["period"]
            if period in active_by_period:
                active_by_period[period].add(row["client__user_id"])

        cohorts = {}
        for period_start, period_end in period_ranges:
            active_patient_ids = active_by_period.get(period_start, set())
            new_patients = 0
            returning_patients = 0
            for patient_id in active_patient_ids:
                first_seen = first_by_patient.get(patient_id)
                if not first_seen:
                    continue
                if period_start <= first_seen < period_end:
                    new_patients += 1
                elif first_seen < period_start:
                    returning_patients += 1

            inactivity_cutoff = period_end - timedelta(days=inactivity_days)
            inactive_patients = sum(
                1
                for last_seen in last_by_patient.values()
                if last_seen is not None and last_seen < inactivity_cutoff
            )

            cohorts[period_start] = {
                "new_patients": new_patients,
                "returning_patients": returning_patients,
                "inactive_patients": inactive_patients,
            }
        return cohorts

    @staticmethod
    def _calculate_growth(*, current, previous) -> float:
        previous_value = float(previous or 0)
        if previous_value == 0:
            return 0.0
        return round(((float(current or 0) - previous_value) / previous_value) * 100.0, 2)

    @staticmethod
    def _trunc_for_group(group_by):
        return {
            "day": TruncDay,
            "week": TruncWeek,
            "month": TruncMonth,
            "year": TruncYear,
        }[group_by]

    @classmethod
    def _build_periods(cls, *, now, group_by, points):
        current_period_start = cls._period_floor(now, group_by)
        starts = []
        cursor = current_period_start
        for _ in range(points):
            starts.append(cursor)
            cursor = cls._add_period(cursor, group_by, -1)
        starts.reverse()
        return starts

    @classmethod
    def _period_floor(cls, dt, group_by):
        if group_by == "day":
            return dt.replace(hour=0, minute=0, second=0, microsecond=0)
        if group_by == "week":
            day_start = dt.replace(hour=0, minute=0, second=0, microsecond=0)
            return day_start - timedelta(days=day_start.weekday())
        if group_by == "month":
            return dt.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if group_by == "year":
            return dt.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
        raise ValidationError("Unsupported group_by")

    @classmethod
    def _next_period_start(cls, period_start, group_by):
        return cls._add_period(period_start, group_by, 1)

    @staticmethod
    def _add_period(dt, group_by, step):
        if group_by == "day":
            return dt + timedelta(days=step)
        if group_by == "week":
            return dt + timedelta(weeks=step)
        if group_by == "month":
            month = dt.month - 1 + step
            year = dt.year + month // 12
            month = month % 12 + 1
            return dt.replace(year=year, month=month, day=1)
        if group_by == "year":
            return dt.replace(year=dt.year + step, month=1, day=1)
        raise ValidationError("Unsupported group_by")

    @staticmethod
    def _build_kpis(points_data):
        total_revenue = sum((point["revenue"] for point in points_data), Decimal("0.00"))
        total_appointments = sum(point["appointments"] for point in points_data)
        total_completed_sessions = sum(point["completed_sessions"] for point in points_data)
        completion_rate = (
            (total_completed_sessions / total_appointments) * 100.0
            if total_appointments
            else 0.0
        )
        latest_patient_growth = points_data[-1]["patients_growth_pct"] if points_data else 0.0
        return {
            "total_revenue": total_revenue,
            "total_appointments": total_appointments,
            "completion_rate": round(completion_rate, 2),
            "patient_growth_pct": latest_patient_growth,
        }

    @staticmethod
    def _build_graphs(points_data):
        return {
            "appointments_over_time": [
                {"period": point["period"], "value": point["appointments"]}
                for point in points_data
            ],
            "revenue_over_time": [
                {"period": point["period"], "value": point["revenue"]}
                for point in points_data
            ],
            "session_completion_over_time": [
                {"period": point["period"], "value": point["completion_rate"]}
                for point in points_data
            ],
            "patient_cohort_distribution": [
                {
                    "period": point["period"],
                    "new_patients": point["new_patients"],
                    "returning_patients": point["returning_patients"],
                    "inactive_patients": point["inactive_patients"],
                }
                for point in points_data
            ],
        }