from django.db import transaction, models
from django.db.models import F
from rest_framework.exceptions import ValidationError, NotFound
from django.utils import timezone
from django.db.models.functions import Cast
from django.db.models import DurationField
from .models import Slot
from features.therapists.models import TherapistProfile
from features.appointments.models import Appointment
from django.shortcuts import get_object_or_404

class SlotService:

    @staticmethod
    def create_slot(therapist, start_time, duration):
        if start_time < timezone.now():
            raise ValidationError("Start time cannot be in past")
        
        if duration <= 0:
            raise ValidationError("Duration must be positive")
        
        new_end_time = start_time + timezone.timedelta(minutes=duration)
        # Check for overlapping slots for the same therapist
        overlapping_slots = Slot.objects.filter(
            therapist=therapist
        ).annotate(
            end_time = models.ExpressionWrapper(
                F('start_time') + Cast(F('duration')*60, output_field=DurationField()),
                output_field=models.DateTimeField()
            )
        ).filter(
            start_time__lt=new_end_time,
            end_time__gt=start_time
        )

        if overlapping_slots.exists():
            raise ValidationError("This slot overlaps with an existing slot for the therapist.")
        
        return Slot.objects.create(therapist=therapist, start_time=start_time, duration=duration)
    
    @staticmethod
    def get_available_slots(therapist):
        return (
            Slot.objects
            .filter(
                therapist=therapist,
                is_booked=False,
                start_time__gte=timezone.now()
            )
            .order_by("start_time")
        )

    @staticmethod
    def get_available_slots_by_therapist_id(therapist_id):
        therapist = get_object_or_404(TherapistProfile, id=therapist_id)
        return SlotService.get_available_slots(therapist)

    @staticmethod
    def get_available_slots_by_appointment_id(appointment_id):
        appointment = get_object_or_404(
            Appointment.objects.select_related("therapist"),
            id=appointment_id
        )
        return SlotService.get_available_slots(appointment.therapist)