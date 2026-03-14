from django.utils import timezone
from datetime import timedelta
from django.db import transaction
from rest_framework.exceptions import PermissionDenied, ValidationError, NotFound
from features.appointments.models import Appointment, ChangeRequest
from features.intake_forms.services import IntakeFormService
from features.slots.models import Slot
from features.users.models import User
from features.notifications.services.notification_services import NotificationService
from features.payments.models import Payment
from features.payments.services.stripe_services import StripeService
import logging

logger = logging.getLogger(__name__)


RESERVATION_TIMEOUT_MINUTES = 15


class AppointmentService:

    ''' Appointment Booking Flow '''
    @staticmethod
    @transaction.atomic
    def reserve_appointment_slot(*, user, client, therapist_id, slot_id):
        # Add a check to ensure that only clients can reserve appointments
        if user.role != User.Role.CLIENT:
            raise PermissionDenied("Only clients can reserve appointments.")

        try:
            slot = Slot.objects.select_for_update().get(id=slot_id, therapist_id=therapist_id) # Lock the slot row for update to prevent race conditions
        except Slot.DoesNotExist:
            raise ValidationError("Slot does not exist.")
        
        if slot.start_time <= timezone.now():
            raise ValidationError("Cannot book past slot.")
        
        # Check if the slot is already booked or has an active appointment
        if Appointment.objects.filter(
            slot=slot,
            status__in=[
                Appointment.AppointmentStatus.RESERVED,
                Appointment.AppointmentStatus.PAYMENT_PENDING,
                Appointment.AppointmentStatus.SCHEDULED,
            ],
        ).exists():
            raise ValidationError("Slot already reserved.")
        
        # Calculate the end time of the appointment based on the slot's start time and duration
        slot_end_time = slot.start_time + timedelta(minutes=slot.duration)

        # Create the appointment with the reserved status and set the expiration time
        appointment = Appointment.objects.create(
            client=client,
            therapist=slot.therapist,
            slot=slot,
            scheduled_start=slot.start_time,
            scheduled_end=slot_end_time,
            status=Appointment.AppointmentStatus.RESERVED,
            expires_at=timezone.now() + timedelta(minutes=RESERVATION_TIMEOUT_MINUTES)
        )

        # Mark the slot as booked
        slot.is_booked = True
        slot.save()

        return appointment
    
    @staticmethod
    @transaction.atomic
    def submit_appointment_intake(*, user, appointment_id, intake_data):

        try:
            # Lock the appointment row for update to prevent race conditions
            appointment = Appointment.objects.select_for_update().get(id=appointment_id)
        except Appointment.DoesNotExist:
            raise ValidationError("Appointment does not exist.")

        if user.role != User.Role.CLIENT or user != appointment.client.user:
            raise PermissionDenied("Only clients that own the appointment can submit intake forms.")
        
        # Ensure that the appointment is in a state where intake can be submitted or updated
        if appointment.status not in [
            Appointment.AppointmentStatus.RESERVED,
            Appointment.AppointmentStatus.INTAKE_COMPLETED,
        ]:
            raise ValidationError("Intake cannot be modified in current appointment state.")
        
        IntakeFormService.create_or_update_intake_form(appointment, intake_data)

        # If the appointment was just reserved, we update its status to indicate that intake has been completed
        if appointment.status == Appointment.AppointmentStatus.RESERVED:
            appointment.status = Appointment.AppointmentStatus.INTAKE_COMPLETED
            appointment.save(update_fields=["status"])

        return appointment
    

    @staticmethod
    def handle_payment_success(payment):

        appointment = payment.appointment

        appointment.status = Appointment.AppointmentStatus.SCHEDULED
        appointment.save(update_fields=["status"])

        # Client notification
        title = "Payment Successful"

        message = (
            f"Your payment for appointment #{appointment.id} "
            f"scheduled at {appointment.scheduled_start} was successful."
        )

        NotificationService.notify_user(
            user=appointment.client.user,
            title=title,
            message=message,
            metadata={
                "appointment_id": appointment.id,
                "payment_id": payment.id
            },
        )

        # Therapist notification
        therapist_title = "New Appointment Booked"

        therapist_message = (
            f"A new appointment has been booked by "
            f"{appointment.client.user.name} "
            f"for {appointment.scheduled_start}."
        )

        NotificationService.notify_user(
            user=appointment.therapist.user,
            title=therapist_title,
            message=therapist_message,
            metadata={
                "appointment_id": appointment.id
            },
        )
    
    ''' Appointment Details '''
    @staticmethod
    def get_appointment_details(*, user, appointment_id):
        appointment = Appointment.objects.get(id=appointment_id)

        if user.role == User.Role.CLIENT and user != appointment.client.user:
            raise PermissionDenied("Clients can only view their own appointments.")
        elif user.role == User.Role.THERAPIST and user != appointment.therapist.user:
            raise PermissionDenied("Therapists can only view their own appointments.")

        return appointment
    
    ''' Appointments List by status '''
    @staticmethod
    @transaction.atomic
    def list_appointments_by_status(user, status):
        # Clients can only see their own; therapists can see their own appointments
        appointments_query_set = Appointment.objects.select_related("therapist__user", "client__user")
        if user.role == user.Role.CLIENT:
            appointments_query_set = appointments_query_set.filter(client__user=user)
        elif user.role == user.Role.THERAPIST:
            appointments_query_set = appointments_query_set.filter(therapist__user=user)

        if status:
            appointments_query_set = appointments_query_set.filter(status=status)
        return appointments_query_set.order_by("scheduled_start")
 