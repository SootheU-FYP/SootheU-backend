from datetime import timedelta

from django.db.models import Count, Max, Min, OuterRef, Subquery
from django.utils import timezone
from rest_framework.exceptions import NotFound

from features.appointments.models import Appointment
from features.clients.models import Client


class TherapistPatientsService:
    @staticmethod
    def _resolve_name(user):
        first_name = getattr(user, "first_name", "") or ""
        last_name = getattr(user, "last_name", "") or ""
        full_name = f"{first_name} {last_name}".strip()
        if full_name:
            return full_name
        if getattr(user, "name", None):
            return user.name
        return user.email

    @classmethod
    def list_clients(cls, *, therapist, limit=10, offset=0):
        now = timezone.now()
        latest_status_subquery = (
            Appointment.objects.filter(
                therapist=therapist,
                client_id=OuterRef("client_id"),
            )
            .order_by("-scheduled_start")
            .values("status")[:1]
        )
        summary = list(
            Appointment.objects.filter(therapist=therapist)
            .values("client_id")
            .annotate(
                last_appointment_time=Max("scheduled_start"),
                total_appointments=Count("id"),
                latest_appointment_status=Subquery(latest_status_subquery),
            )
            .order_by("-last_appointment_time")[offset : offset + limit]
        )
        client_ids = [row["client_id"] for row in summary]
        clients_by_id = {
            client.id: client
            for client in Client.objects.select_related("user").filter(id__in=client_ids)
        }

        results = []
        for row in summary:
            client = clients_by_id.get(row["client_id"])
            if not client or not getattr(client, "user", None):
                continue
            last_time = row["last_appointment_time"]
            results.append(
                {
                    "id": client.id,
                    "name": cls._resolve_name(client.user),
                    "latest_appointment_status": row["latest_appointment_status"],
                    "active_status": (
                        "active"
                        if last_time and last_time >= now - timedelta(days=30)
                        else "inactive"
                    ),
                    "last_appointment_time": last_time,
                    "total_appointments": int(row["total_appointments"] or 0),
                }
            )
        return results

    @classmethod
    def client_detail(cls, *, therapist, client_id):
        latest_appointment = (
            Appointment.objects.filter(therapist=therapist, client_id=client_id)
            .select_related("client", "client__user", "intake_form")
            .order_by("-scheduled_start")
            .first()
        )
        if not latest_appointment:
            raise NotFound("Patient not found for this therapist.")

        summary = Appointment.objects.filter(
            therapist=therapist,
            client_id=client_id,
        ).aggregate(
            total_appointments=Count("id"),
            first_appointment_date=Min("scheduled_start"),
            last_appointment_date=Max("scheduled_start"),
        )

        intake_form = getattr(latest_appointment, "intake_form", None)
        intake_payload = None
        if intake_form:
            intake_payload = {
                "reasons": intake_form.reasons or [],
                "other_reason": intake_form.other_reason,
                "description": intake_form.description,
                "emotional_state": intake_form.emotional_state,
                "session_style": intake_form.session_style,
                "consent": intake_form.consent,
                "submitted_at": intake_form.submitted_at,
            }

        return {
            "id": latest_appointment.client.id,
            "name": cls._resolve_name(latest_appointment.client.user),
            "email": latest_appointment.client.user.email,
            "summary": {
                "total_appointments": int(summary["total_appointments"] or 0),
                "first_appointment_date": summary["first_appointment_date"],
                "last_appointment_date": summary["last_appointment_date"],
            },
            "latest_intake_form": intake_payload,
            "latest_appointment": {
                "status": latest_appointment.status,
                "scheduled_start": latest_appointment.scheduled_start,
                "scheduled_end": latest_appointment.scheduled_end,
            },
        }