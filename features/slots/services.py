from django.db import transaction, models
from django.db.models import F
from rest_framework.exceptions import ValidationError, NotFound
from django.utils import timezone
from django.db.models.functions import Cast
from django.db.models import DurationField
from .models import Slot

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
        return Slot.objects.filter(therapist=therapist, is_booked=False, start_time__gte=timezone.now()).order_by('start_time')
    
    @staticmethod
    @transaction.atomic
    def book_slot(slot_id):
        try:
            slot = Slot.objects.select_for_update().get(id=slot_id) # Lock the slot for update to prevent race conditions and stops double booking in concurrent requests
        except Slot.DoesNotExist:
            raise NotFound('Slot does not exist')
        
        if slot.is_booked:
            raise ValidationError('Slot is already booked')
        
        if slot.start_time < timezone.now():
            raise ValidationError('Cannot book a slot in the past')
        
        slot.is_booked = True
        slot.save()
        return slot

