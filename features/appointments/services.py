from django.utils import timezone
from datetime import timedelta
from django.db import transaction
from rest_framework.exceptions import PermissionDenied, ValidationError, NotFound
from features.appointments.models import Appointment, ChangeRequest, ChangeMode
from features.intake_forms.services import IntakeFormService
from features.slots.models import Slot
from features.users.models import User
from features.notifications.services.notification_services import NotificationService
from features.payments.services.payment_services import PaymentService
from features.appointment_sessions.services.session_services import SessionServices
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
            raise NotFound("Slot does not exist.")
        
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

        #get fee from therapist profile
        appointment_fee = slot.therapist.session_charge
        # Create the appointment with the reserved status and set the expiration time
        appointment = Appointment.objects.create(
            client=client,
            therapist=slot.therapist,
            slot=slot,
            scheduled_start=slot.start_time,
            scheduled_end=slot_end_time,
            status=Appointment.AppointmentStatus.RESERVED,
            expires_at=timezone.now() + timedelta(minutes=RESERVATION_TIMEOUT_MINUTES),
            fee=appointment_fee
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
            raise NotFound("Appointment does not exist.")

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

        SessionServices.create_session_for_appointment(appointment)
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
                "type": "payment",
                "appointment_id": appointment.id,
                "payment_id": payment.id
            },
        )

        appointment_notification_title = "Appointment Confirmed"
        appointment_notification_message = (
            f"Your appointment #{appointment.id} with "
            f"{appointment.therapist.user.name} is confirmed at {appointment.scheduled_start}."
        )
        NotificationService.notify_user(
            user=appointment.client.user,
            title=appointment_notification_title,
            message=appointment_notification_message,
            metadata={
                "type": "appointment_success",
                "appointment_id": appointment.id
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
                "type": "appointment_scheduled",
                "appointment_id": appointment.id
            },
        )
    
    ''' Appointment Details '''
    @staticmethod
    def get_appointment_details(*, user, appointment_id):
        appointment = Appointment.objects.select_related(
            "therapist",
            "therapist__user",
            "appointment_session",
            "slot",
        ).prefetch_related(
            "therapist__specialities"
        ).get(id=appointment_id)

        if user.role == User.Role.CLIENT and user != appointment.client.user:
            raise PermissionDenied(
                "Clients can only view their own appointments."
            )

        elif user.role == User.Role.THERAPIST and user != appointment.therapist.user:
            raise PermissionDenied(
                "Therapists can only view their own appointments."
            )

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
    
    ''' Appointment Rescheduling Flow '''
    @staticmethod
    @transaction.atomic
    def propose_reschedule(*, user, appointment_id, new_slot_id, initiator_type):
        # Validate appointment
        try:
            appointment = Appointment.objects.select_for_update().get(id=appointment_id)
        except Appointment.DoesNotExist:
            raise NotFound("Appointment not found.")
        
        if appointment.status != Appointment.AppointmentStatus.SCHEDULED:
            raise ValidationError("Only scheduled appointments can be rescheduled.")
        # Permission Checks
        if user.role == user.Role.CLIENT and appointment.client.user != user:
            raise PermissionDenied("Clients can only propose reschedules for their own appointments.")
        if user.role == user.Role.THERAPIST and appointment.therapist.user != user:
            raise PermissionDenied("Therapists can only propose reschedules for their own appointments.")

        # Validate slot exists and belongs to same therapist
        try:
            slot = Slot.objects.select_for_update().get(id=new_slot_id)
        except Slot.DoesNotExist:
            raise NotFound("Slot does not exist.")

        if slot.therapist != appointment.therapist:
            raise ValidationError("Selected slot does not belong to the appointment's therapist.")

        if slot.is_booked:
            raise ValidationError("Selected slot is already booked.")

        # Tentatively reserve the slot for this change request
        slot.is_booked = True
        slot.save(update_fields=["is_booked"])

        change_request = ChangeRequest.objects.create(
            appointment=appointment,
            user=user,
            initiator_type=initiator_type,
            mode="RESCHEDULE",
            proposed_slot=slot,
            submitted_at=timezone.now(),
            status="PENDING"
        )

        return {"change_request_id": getattr(change_request, "change_request_id", change_request.id), "proposed_slot_id": str(slot.id)}

    @staticmethod
    @transaction.atomic
    def confirm_reschedule(*, user, appointment_id, reason=None, details=None):
        # Lock appointment & find change request
        try:
            appointment = Appointment.objects.select_for_update().get(id=appointment_id)
        except Appointment.DoesNotExist:
            raise NotFound("Appointment not found.")
        
        if appointment.status != Appointment.AppointmentStatus.SCHEDULED:
            raise ValidationError("Only scheduled appointments can be rescheduled.")    
        
        try:
            appointment_change_request = ChangeRequest.objects.select_for_update().get(
                appointment_id=appointment_id,
                mode=ChangeMode.RESCHEDULE,
                status="PENDING",
            )
        except ChangeRequest.DoesNotExist:
            raise NotFound("Change request not found.")

        # permission: only participants can confirm
        if user not in (appointment.client.user, appointment.therapist.user):
            raise PermissionDenied("You cannot confirm this reschedule.")

        if appointment_change_request.mode != "RESCHEDULE":
            raise ValidationError("Change request is not a reschedule.")

        if appointment_change_request.status != "PENDING":
            raise ValidationError("Change request is not pending.")
        

        if not appointment_change_request.proposed_slot:
            raise ValidationError("Proposed slot not found in change request.")

        # load new slot
        try:
            new_slot = Slot.objects.select_for_update().get(id=appointment_change_request.proposed_slot.id)
        except Slot.DoesNotExist:
            raise NotFound("Proposed slot no longer exists.")

        # perform reschedule: free old slot, assign new slot, update times
        old_slot = appointment.slot
        appointment.slot = new_slot
        appointment.scheduled_start = new_slot.start_time
        appointment.scheduled_end = new_slot.start_time + timezone.timedelta(minutes=new_slot.duration)
        appointment.status = Appointment.AppointmentStatus.RESCHEDULED
        appointment.save(update_fields=["slot", "scheduled_start", "scheduled_end", "status"])

        # free old slot
        if old_slot:
            old_slot.is_booked = False
            old_slot.save(update_fields=["is_booked"])

        # mark change request processed
        appointment_change_request.status = "APPROVED"
        appointment_change_request.processed_at = timezone.now()
        appointment_change_request.reason = reason
        if details:
            appointment_change_request.details = details
        appointment_change_request.save(update_fields=["status", "processed_at", "reason", "details"])

        # Reschedule session
        SessionServices.reschedule_session_for_appointment(appointment=appointment)

        # notify both parties
        title_client = "Appointment Rescheduled"
        message_client = f"Your appointment #{appointment.id}  with {appointment.therapist.user.name} has been rescheduled to {appointment.scheduled_start}."

        NotificationService.notify_user(user=appointment.client.user, title=title_client, message=message_client, metadata={"type": "appointment_rescheduled", "appointment_id": appointment.id})

        title_therapist = "Appointment Rescheduled"
        message_therapist = f"Appointment #{appointment.id} with {appointment.client.user.name} has been rescheduled to {appointment.scheduled_start}."

        NotificationService.notify_user(user=appointment.therapist.user, title=title_therapist, message=message_therapist, metadata={"type": "appointment_rescheduled", "appointment_id": appointment.id})

        return appointment
    

    ''' Appointment Cancelling Flow '''
    @staticmethod
    @transaction.atomic
    def cancel_appointment(*, user, appointment_id, reason=None, details=None, initiator_type="CLIENT"):
        try:
            appointment = Appointment.objects.select_for_update().get(id=appointment_id)
        except Appointment.DoesNotExist:
            raise NotFound("Appointment not found.")
        
        if appointment.status not in [Appointment.AppointmentStatus.SCHEDULED, Appointment.AppointmentStatus.RESCHEDULED]:
            raise ValidationError("Only scheduled appointments can be cancelled.")
        
        # permission: only owners or therapist can cancel
        if user.role == user.Role.CLIENT and appointment.client.user != user:
            raise PermissionDenied("Clients can only cancel their own appointment.")
        if user.role == user.Role.THERAPIST and appointment.therapist.user != user:
            raise PermissionDenied("Therapists can only cancel their own appointments.")

        # Create change request record
        appointment_change_request = ChangeRequest.objects.create(
            appointment=appointment,
            user=user,
            initiator_type=initiator_type,
            mode="CANCEL",
            reason=reason,
            details=details,
            submitted_at=timezone.now(),
            status="PENDING"
        )

        # refund payment
        refund_result = PaymentService.refund_payment_for_appointment(appointment)

        # Notify Client about Refund
        if refund_result:    
            NotificationService.notify_user(
                user=appointment.client.user,
                title="Payment Refunded",
                message=f"Your payment for appointment #{appointment.id} has been refunded.",
                metadata={
                    "type": "payment",
                    "appointment_id": appointment.id
                },
            )
        # mark appointment canceled and free slot
        appointment.status = Appointment.AppointmentStatus.CANCELLED
        appointment.save(update_fields=["status"])

        SessionServices.cancel_session(appointment.appointment_session)
        slot = appointment.slot
        if slot:
            slot.is_booked = False
            slot.save(update_fields=["is_booked"])

        # finalize change request
        appointment_change_request.status = "APPROVED"
        appointment_change_request.processed_at = timezone.now()
        appointment_change_request.save(update_fields=["status", "processed_at"])

        # notifications
        title = "Appointment Cancelled"
        message = f"Appointment #{appointment.id} scheduled at {appointment.scheduled_start} has been cancelled."

        NotificationService.notify_user(user=appointment.client.user, title=title, message=message, metadata={"type": "appointment_cancelled", "appointment_id": appointment.id})
        NotificationService.notify_user(user=appointment.therapist.user, title="Appointment Cancelled", message=f"{appointment.client.user.name} cancelled the appointment {appointment.id}.", metadata={"type": "appointment_cancelled", "appointment_id": appointment.id})

        return {"appointment_id": appointment.id, "refund": bool(refund_result)}
    

    def handle_appointment_no_show(appointment):
        appointment.status = Appointment.AppointmentStatus.NO_SHOW
        appointment.save(update_fields=["status"])

        # notify therapist of no-show
        title = "Client No-Show"
        message = f"{appointment.client.user.name} did not show up for appointment #{appointment.id} scheduled at {appointment.scheduled_start}."

        NotificationService.notify_user(user=appointment.therapist.user, title=title, message=message, metadata={"type": "appointment_no_show", "appointment_id": appointment.id})

    def handle_appointment_completion(appointment):
        appointment.status = Appointment.AppointmentStatus.COMPLETED
        appointment.save(update_fields=["status"])

        # notify client of completion
        title = "Appointment Completed"
        message = f"Your appointment #{appointment.id} scheduled at {appointment.scheduled_start} has been marked as completed."

        NotificationService.notify_user(user=appointment.client.user, title=title, message=message, metadata={"type": "appointment_completed", "appointment_id": appointment.id})