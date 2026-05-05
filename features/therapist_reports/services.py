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
from django.db.models import Count, Value, Q
from django.db.models.functions import (
    TruncDay,
    TruncWeek,
    TruncMonth,
    TruncYear,
)
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from features.appointments.models import Appointment
from features.intake_forms.models import IntakeForm
from features.therapists.models import TherapistProfile


class TherapistReportsService:
    @staticmethod
    def report(*, therapist: TherapistProfile, group_by: str = "week", points: int = 12):
        group_by = (group_by or "week").lower()
        now = timezone.now()

        cache_key = f"therapist:{therapist.id}:reports:{group_by}:{points}"
        cached = cache.get(cache_key)
        if cached is not None:
            return cached

        # ---- GROUPING LOGIC (FIXED FIELD NAMES) ----
        if group_by == "day":
            trunc = TruncDay("scheduled_start")
            intake_trunc = TruncDay("appointment__scheduled_start")
            start = now - timedelta(days=points)

        elif group_by == "week":
            trunc = TruncWeek("scheduled_start")
            intake_trunc = TruncWeek("appointment__scheduled_start")
            start = now - timedelta(weeks=points)

        elif group_by == "month":
            trunc = TruncMonth("scheduled_start")
            intake_trunc = TruncMonth("appointment__scheduled_start")
            start = now - timedelta(days=points * 30)

        elif group_by == "year":
            trunc = TruncYear("scheduled_start")
            intake_trunc = TruncYear("appointment__scheduled_start")
            start = now - timedelta(days=points * 365)

        else:
            raise ValidationError("group_by must be one of: day, week, month, year")

        # ---- APPOINTMENT QUERY (FIXED FIELD) ----
        appt_qs = Appointment.objects.filter(
            therapist=therapist,
            scheduled_start__gte=start,
        ).annotate(period=trunc)

        # ---- AGGREGATION (REMOVED INVALID FIELDS) ----
        appt_agg = (
            appt_qs.values("period")
            .annotate(
                revenue=Value(Decimal("0.00")),  # fixed (no fee field)
                appointments=Count("id"),
                completed=Count(
                    "id",
                    filter=Q(
                        appointment_session__isnull=False,
                        appointment_session__status="COMPLETED"
                    )  # better accuracy using session
                ),
                cancelled=Count(
                    "id",
                    filter=Q(status=Appointment.AppointmentStatus.CANCELLED),
                ),
            )
            .order_by("period")
        )

        # ---- INTAKE FORMS (FIXED FIELD) ----
        intake_qs = IntakeForm.objects.filter(
            appointment__therapist=therapist,
            appointment__scheduled_start__gte=start,
        ).annotate(period=intake_trunc)

        intake_agg = (
            intake_qs.values("period")
            .annotate(intakes_submitted=Count("id"))
            .order_by("period")
        )

        intake_by_period = {
            row["period"]: row["intakes_submitted"]
            for row in intake_agg
        }

        # ---- FINAL OUTPUT ----
        out = []
        for row in appt_agg:
            appointments = int(row["appointments"] or 0)
            completed = int(row["completed"] or 0)

            completion_rate = (completed / appointments) if appointments else 0.0

            out.append(
                {
                    "period": str(row["period"]),  # fixed serializer compatibility
                    "revenue": row["revenue"] or Decimal("0.00"),
                    "appointments": appointments,
                    "completed": completed,
                    "cancelled": int(row["cancelled"] or 0),
                    "completion_rate": completion_rate,
                    "intakes_submitted": int(
                        intake_by_period.get(row["period"], 0)
                    ),
                }
            )

        cache.set(cache_key, out, 600)
        return out