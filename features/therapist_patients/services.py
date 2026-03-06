from __future__ import annotations

from django.db.models import Count, Max, Q, OuterRef, Subquery
from django.utils import timezone
from rest_framework.exceptions import NotFound

from features.appointments.models import Appointment
from features.therapists.models import TherapistProfile
from features.users.models import User


class TherapistPatientsService:
    @staticmethod
    def list_patients(*, therapist: TherapistProfile, search: str | None = None):
        """
        Return patient banners ordered by latest appointment datetime.
        """

        appt_qs = Appointment.objects.filter(therapist=therapist).select_related(
            "client"
        )

        if search:
            s = search.strip()
            if s:
                appt_qs = appt_qs.filter(
                    Q(client__first_name__icontains=s)
                    | Q(client__last_name__icontains=s)
                    | Q(client__email__icontains=s)
                    | Q(intake_form__description__icontains=s)
                )

        latest_appt = (
            Appointment.objects.filter(therapist=therapist, client_id=OuterRef("client_id"))
            .order_by("-appointment_datetime")
        )

        summary = (
            appt_qs.values("client_id")
            .annotate(
                latest_time=Max("appointment_datetime"),
                latest_status=Subquery(latest_appt.values("status")[:1]),
                appt_count=Count("id"),
            )
            .order_by("-latest_time")
        )

        # Fetch user objects for names in one query
        client_ids = [row["client_id"] for row in summary]
        users = {
            u.id: u
            for u in User.objects.filter(id__in=client_ids).only(
                "id", "first_name", "last_name", "email"
            )
        }

        now = timezone.now()
        out = []
        for row in summary:
            u = users.get(row["client_id"])
            if not u:
                continue
            name = " ".join(p for p in [u.first_name, u.last_name] if p).strip() or u.email
            schedule_time = row["latest_time"]
            active_status = "active" if schedule_time and schedule_time >= now else "inactive"
            out.append(
                {
                    "id": u.id,
                    "name": name,
                    "appointment_status": row["latest_status"],
                    "active_status": active_status,
                    "schedule_time": schedule_time,
                }
            )

        return out

    @staticmethod
    def patient_detail(*, therapist: TherapistProfile, patient_id: int):
        """
        Patient detail limited to the therapist's relationship with that patient.
        """

        qs = (
            Appointment.objects.filter(therapist=therapist, client_id=patient_id)
            .select_related("client")
            .select_related("intake_form")
            .order_by("-appointment_datetime")
        )

        latest = qs.first()
        if not latest:
            raise NotFound("Patient not found for this therapist.")

        u = latest.client
        name = " ".join(p for p in [u.first_name, u.last_name] if p).strip() or u.email

        intake = getattr(latest, "intake_form", None)
        reasons = ""
        issues_description = ""
        if intake:
            if intake.reasons:
                reasons = ", ".join(intake.reasons)
            if intake.other_reason:
                reasons = (reasons + (", " if reasons else "") + intake.other_reason).strip()
            issues_description = intake.description or ""

        return {
            "id": u.id,
            "name": name,
            "reason_for_appointment": reasons[:255],
            "issues_description": issues_description,
            "number_of_appointments_with_therapist": qs.count(),
        }

