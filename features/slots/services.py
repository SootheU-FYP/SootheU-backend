from django.db import transaction
from .models import Slot

class SlotService:

    @staticmethod
    def create_slot(start_time, month, week_day, duration):
        return Slot.objects.create(start_time=start_time, month=month, week_day=week_day, duration=duration)
    
    @staticmethod
    def get_available_slots(month, week_day):
        return Slot.objects.filter(month=month, week_day=week_day, is_booked=False)
    
    @staticmethod
    @transaction.atomic
    def book_slot(slot_id):
        slot = Slot.objects.select_for_update().get(id=slot_id)
        if slot.is_booked:
            raise Exception("Slot is already booked")
        slot.is_booked = True
        slot.save()
        return slot
