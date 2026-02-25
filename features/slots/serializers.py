from rest_framework import serializers
from .models import Slot
from datetime import timedelta

class SlotSerializer(serializers.ModelSerializer):
    end_time = serializers.SerializerMethodField()

    class Meta:
        model = Slot
        fields = [
            "id",
            "start_time",
            "duration",
            "end_time",
            "is_booked",
        ]

    def get_end_time(self, obj):
        return obj.start_time + timedelta(minutes=obj.duration)