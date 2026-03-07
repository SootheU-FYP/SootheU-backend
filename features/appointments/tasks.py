from celery import shared_task
from django.utils import timezone
from django.db import transaction
from features.appointments.models import Appointment

@shared_task
def expire_unpaid_appointments():

    now = timezone.now()
    print("Running expiration task at:", now)

    with transaction.atomic():
        expired_appointments = Appointment.objects.select_for_update().filter(
            status__in=[
                Appointment.AppointmentStatus.RESERVED,
                Appointment.AppointmentStatus.INTAKE_COMPLETED,
                Appointment.AppointmentStatus.PAYMENT_PENDING,
            ],
            expires_at__lte=now
        ).select_related("slot")

        count = 0

        for appointment in expired_appointments:

            appointment.refresh_from_db()

            if appointment.status not in [
                Appointment.AppointmentStatus.RESERVED,
                Appointment.AppointmentStatus.INTAKE_COMPLETED, 
                Appointment.AppointmentStatus.PAYMENT_PENDING
            ]:
                continue

            appointment.status = Appointment.AppointmentStatus.EXPIRED
            appointment.save()

            slot = appointment.slot
            if slot.is_booked:
                slot.is_booked = False
                slot.save(update_fields=["is_booked"])

            count += 1

    return f"Expired {count} appointments"
