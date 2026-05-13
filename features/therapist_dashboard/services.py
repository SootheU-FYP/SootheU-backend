# from __future__ import annotations

# from datetime import timedelta
# from decimal import Decimal

# from django.core.cache import cache
# from django.db.models import Count, Sum, Value
# from django.db.models import Q
# from django.db.models.functions import Coalesce, TruncDay, TruncWeek, TruncMonth
# from django.db.models.functions import TruncYear
# from django.utils import timezone

# from features.appointments.models import Appointment

# """ calculate_revenue_for_session NEEDS TO BE ADDED BECAUSE IT'S NEEDED
# from features.appointments.services import calculate_revenue_for_session  """
# from features.therapists.models import TherapistProfile


# class TherapistDashboardService:
#     @staticmethod
#     def visits_today(*, therapist: TherapistProfile) -> int:
#         today = timezone.localdate()
#         cache_key = f"therapist:{therapist.id}:dashboard:visits_today:{today.isoformat()}"
#         cached = cache.get(cache_key)
#         if cached is not None:
#             return cached

#         value = (
#             Appointment.objects.filter(
#                 therapist=therapist,
#                 appointment_datetime__date=today,
#                 status=Appointment.AppointmentStatus.SCHEDULED,
#             ).count()
#         )
#         cache.set(cache_key, value, 60)  # 1 minute TTL
#         return value

#     @staticmethod
#     def patient_stats(*, therapist: TherapistProfile) -> dict:
#         today = timezone.localdate()
#         qs = Appointment.objects.filter(therapist=therapist)

#         cache_key = f"therapist:{therapist.id}:dashboard:patient_stats:{today.isoformat()}"
#         cached = cache.get(cache_key)
#         if cached is not None:
#             return cached

#         total_patients = qs.values("client_id").distinct().count()
#         patients_seen_today = (
#             qs.filter(
#                 appointment_datetime__date=today,
#                 status=Appointment.AppointmentStatus.COMPLETED,
#             )
#             .values("client_id")
#             .distinct()
#             .count()
#         )
#         upcoming_patients_today = (
#             qs.filter(
#                 appointment_datetime__date=today,
#                 status=Appointment.AppointmentStatus.SCHEDULED,
#             )
#             .values("client_id")
#             .distinct()
#             .count()
#         )

#         data = {
#             "total_patients": total_patients,
#             "patients_seen_today": patients_seen_today,
#             "upcoming_patients_today": upcoming_patients_today,
#         }
#         cache.set(cache_key, data, 60)
#         return data

#     @staticmethod
#     def appointment_summary(*, therapist: TherapistProfile) -> dict:
#         cache_key = f"therapist:{therapist.id}:dashboard:appointment_summary"
#         cached = cache.get(cache_key)
#         if cached is not None:
#             return cached

#         qs = Appointment.objects.filter(therapist=therapist)
#         agg = qs.aggregate(
#             scheduled=Count("id", filter=Q(status=Appointment.AppointmentStatus.SCHEDULED)),
#             completed=Count("id", filter=Q(status=Appointment.AppointmentStatus.COMPLETED)),
#             cancelled=Count("id", filter=Q(status=Appointment.AppointmentStatus.CANCELLED)),
#         )
#         data = {k: int(v or 0) for k, v in agg.items()}
#         cache.set(cache_key, data, 60)
#         return data

#     @staticmethod
#     def revenue(
#         *, therapist: TherapistProfile, period: str = "weekly", points: int = 12
#     ) -> list[dict]:
#         """
#         Revenue analytics using appointment fees.
#         period: daily|weekly|monthly|yearly
#         Week definition: ISO (TruncWeek uses Monday as start).
#         """

#         period = (period or "").lower()
#         cache_key = f"therapist:{therapist.id}:dashboard:revenue:{period}:{points}"
#         cached = cache.get(cache_key)
#         if cached is not None:
#             return cached
#         now = timezone.now()

#         if period == "daily":
#             trunc = TruncDay("appointment_datetime")
#             start = now - timedelta(days=points)
#         elif period == "monthly":
#             trunc = TruncMonth("appointment_datetime")
#             start = now - timedelta(days=points * 31)
#         elif period == "yearly":
#             trunc = TruncYear("appointment_datetime")
#             start = now - timedelta(days=points * 366)
#         else:
#             # weekly default
#             trunc = TruncWeek("appointment_datetime")
#             start = now - timedelta(weeks=points)

#         qs = (
#             Appointment.objects.filter(
#                 therapist=therapist,
#                 appointment_datetime__gte=start,
#                 status__in=[
#                     Appointment.AppointmentStatus.SCHEDULED,
#                     Appointment.AppointmentStatus.COMPLETED,
#                 ],
#             )
#             .annotate(bucket=trunc)
#             .values("bucket")
#             .annotate(total_revenue=Coalesce(Sum("fee"), Value(Decimal("0.00"))))
#             .order_by("bucket")
#         )

#         data: list[dict] = []
#         for row in qs:
#             total_fee = row["total_revenue"] or Decimal("0.00")
#             """breakdown = calculate_revenue_for_session(therapist, total_fee)"""
#             data.append(
#                 {
#                     "period": row["bucket"],
#                     "total_revenue": total_fee,
#                     #"platform_share": breakdown.platform_share,
#                     #"therapist_share": breakdown.therapist_share,
#                 }
#             )
#         cache.set(cache_key, data, 300)  # 5 minutes
#         return data


from __future__ import annotations

from decimal import Decimal

from django.core.cache import cache
from django.db.models import Count, Q
from django.utils import timezone

from features.appointments.models import Appointment
from features.therapists.models import TherapistProfile


ACTIVE_APPOINTMENT_STATUSES = [
    Appointment.AppointmentStatus.SCHEDULED,
    Appointment.AppointmentStatus.RESCHEDULED,
]


class TherapistDashboardService:

    @staticmethod
    def dashboard_overview(*, therapist: TherapistProfile) -> dict:
        today = timezone.localdate()

        cache_key = (
            f"therapist:{therapist.id}:dashboard:overview:{today.isoformat()}"
        )

        cached = cache.get(cache_key)
        if cached is not None:
            return cached

        today_qs = Appointment.objects.filter(
            therapist=therapist,
            scheduled_start__date=today,
        )

        # -----------------------------
        # Appointment Stats
        # -----------------------------

        stats = today_qs.aggregate(
            today_total=Count("id"),
            scheduled=Count(
                "id",
                filter=Q(
                    status__in=[
                        Appointment.AppointmentStatus.SCHEDULED,
                        Appointment.AppointmentStatus.RESCHEDULED,
                    ]
                ),
            ),
            completed=Count(
                "id",
                filter=Q(status=Appointment.AppointmentStatus.COMPLETED),
            ),
            cancelled=Count(
                "id",
                filter=Q(status=Appointment.AppointmentStatus.CANCELLED),
            ),
            expired=Count(
                "id",
                filter=Q(status=Appointment.AppointmentStatus.EXPIRED),
            ),
            no_show=Count(
                "id",
                filter=Q(status=Appointment.AppointmentStatus.NO_SHOW),
            ),
        )

        # -----------------------------
        # Revenue Today
        # -----------------------------

        completed_today = today_qs.filter(
            status=Appointment.AppointmentStatus.COMPLETED
        ).count()

        today_revenue = (
            # Decimal(completed_today) * therapist.session_charge
            Decimal(completed_today) * Decimal(str(therapist.session_charge))
        )

        # -----------------------------
        # New vs Returning Patients
        # -----------------------------

        todays_client_ids = (
            today_qs.values_list("client_id", flat=True).distinct()
        )

        new_patients_today = 0
        returning_patients_today = 0

        for client_id in todays_client_ids:

            previous_exists = Appointment.objects.filter(
                therapist=therapist,
                client_id=client_id,
                scheduled_start__date__lt=today,
            ).exists()

            if previous_exists:
                returning_patients_today += 1
            else:
                new_patients_today += 1

        # -----------------------------
        # Upcoming Today
        # -----------------------------

        upcoming_qs = (
            today_qs.filter(
                status__in=ACTIVE_APPOINTMENT_STATUSES,
                scheduled_start__gte=timezone.now(),
            )
            .select_related("client__user")
            .order_by("scheduled_start")[:5]
        )

        upcoming_today = [
            {
                "appointment_id": appointment.id,
                "client_name": appointment.client.user.name,
                "scheduled_start": appointment.scheduled_start,
                "status": appointment.status,
            }
            for appointment in upcoming_qs
        ]

        data = {
            "stats": {
                **stats,
                "today_revenue": today_revenue,
                "new_patients_today": new_patients_today,
                "returning_patients_today": returning_patients_today,
            },
            "upcoming_today": upcoming_today,
        }

        cache.set(cache_key, data, 60)

        return data
