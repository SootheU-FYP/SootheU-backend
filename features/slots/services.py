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

    @staticmethod
    def get_therapist_all_slots(therapist):
        """Get all slots for a therapist (both booked and available)"""
        return Slot.objects.filter(therapist=therapist).order_by("start_time")

    @staticmethod
    def get_therapist_future_slots(therapist):
        """Get all future slots for a therapist"""
        return Slot.objects.filter(
            therapist=therapist,
            start_time__gte=timezone.now()
        ).order_by("start_time")

    @staticmethod
    def create_therapist_slot(therapist, start_time, duration):
        """Create a new slot for therapist with overlap validation"""
        if start_time < timezone.now():
            raise ValidationError("Start time cannot be in the past.")
        
        if duration <= 0:
            raise ValidationError("Duration must be greater than 0.")
        
        new_end_time = start_time + timezone.timedelta(minutes=duration)
        
        # Check for overlapping slots for the same therapist
        # overlapping_slots = Slot.objects.filter(
        #     therapist=therapist
        # ).annotate(
        #     end_time=models.ExpressionWrapper(
        #         F('start_time') + Cast(F('duration')*60, output_field=DurationField()),
        #         output_field=models.DateTimeField()
        #     )
        # ).filter(
        #     start_time__lt=new_end_time,
        #     end_time__gt=start_time
        # )

        # if overlapping_slots.exists():
        #     raise ValidationError("This slot overlaps with an existing slot.")
        

        # Check for overlapping slots for the same therapist
        existing_slots = Slot.objects.filter(therapist=therapist)

        for slot in existing_slots:
            slot_end_time = slot.start_time + timezone.timedelta(minutes=slot.duration)

            if slot.start_time < new_end_time and slot_end_time > start_time:
                raise ValidationError("This slot overlaps with an existing slot.")
    
        return Slot.objects.create(
            therapist=therapist,
            start_time=start_time,
            duration=duration
        )

    @staticmethod
    def update_therapist_slot(slot, start_time=None, duration=None):
        """Update a slot for therapist with validation"""
        # Cannot modify booked slots
        if slot.is_booked:
            raise ValidationError("Cannot modify a booked slot.")
        
        # Use existing values if not provided
        start_time = start_time if start_time is not None else slot.start_time
        duration = duration if duration is not None else slot.duration

        if start_time < timezone.now():
            raise ValidationError("Start time cannot be in the past.")
        
        if duration <= 0:
            raise ValidationError("Duration must be greater than 0.")
        
        new_end_time = start_time + timezone.timedelta(minutes=duration)
        
        # Check for overlapping slots (excluding current slot)
        # overlapping_slots = Slot.objects.filter(
        #     therapist=slot.therapist
        # ).exclude(id=slot.id).annotate(
        #     end_time=models.ExpressionWrapper(
        #         F('start_time') + Cast(F('duration')*60, output_field=DurationField()),
        #         output_field=models.DateTimeField()
        #     )
        # ).filter(
        #     start_time__lt=new_end_time,
        #     end_time__gt=start_time
        # )

        # if overlapping_slots.exists():
        #     raise ValidationError("This slot overlaps with an existing slot.")
        

        existing_slots = Slot.objects.filter(
                therapist=slot.therapist
            ).exclude(id=slot.id)

        for existing_slot in existing_slots:
            existing_end_time = (
                existing_slot.start_time +
                timezone.timedelta(minutes=existing_slot.duration)
            )

            if (
                existing_slot.start_time < new_end_time
                and existing_end_time > start_time
            ):
                raise ValidationError(
                    "This slot overlaps with an existing slot."
                )
        slot.start_time = start_time
        slot.duration = duration
        slot.save()
        return slot

    @staticmethod
    def delete_therapist_slot(slot):
        """Delete a slot for therapist"""
        if slot.is_booked:
            raise ValidationError("Cannot delete a booked slot.")
        slot.delete()

    @staticmethod
    def get_slot_by_id(slot_id):
        """Get slot by ID"""
        return get_object_or_404(Slot, id=slot_id)