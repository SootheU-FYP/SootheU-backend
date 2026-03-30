from django.core.management.base import BaseCommand
from django.utils import timezone
from django.db import transaction
from features.appointments.models import Appointment

class Command(BaseCommand):
    help = 'Expires appointments that have passed their expiration time'

    # This command should be run periodically (e.g., every 5 minutes) to ensure that expired appointments are properly marked and their slots are freed up.
    @transaction.atomic
    def handle(self, *args, **options):
        now = timezone.now()
        expired_appointments = Appointment.objects.filter(
            status__in=[
                Appointment.AppointmentStatus.RESERVED,
                Appointment.AppointmentStatus.PAYMENT_PENDING,
            ],
            expires_at__lte=now
        ).select_related('slot')

        count = 0

        for appointment in expired_appointments:
            with transaction.atomic():
                # Refresh the appointment to ensure we have the latest data
                appointment.refresh_from_db()

                # Check if the appointment is still in a state that can be expired
                if appointment.status not in [
                    Appointment.AppointmentStatus.RESERVED,
                    Appointment.AppointmentStatus.PAYMENT_PENDING,
                ]:
                    continue
                appointment.status = Appointment.AppointmentStatus.EXPIRED
                appointment.save()
                # Mark the slot as available again
                slot = appointment.slot
                slot.is_booked = False
                slot.save()
                count += 1

        self.stdout.write(self.style.SUCCESS(f'Successfully expired {count} appointments.'))