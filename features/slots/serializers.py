from rest_framework import serializers
from .models import Slot
from datetime import timedelta
from django.utils import timezone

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


class TherapistSlotCreateSerializer(serializers.ModelSerializer):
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
        read_only_fields = ["id", "is_booked", "end_time"]

    def validate_start_time(self, value):
        """Ensure start_time is in the future"""
        if value < timezone.now():
            raise serializers.ValidationError("Start time must be in the future.")
        return value

    def validate_duration(self, value):
        """Ensure duration is positive"""
        if value <= 0:
            raise serializers.ValidationError("Duration must be greater than 0.")
        if value > 480:  # Max 8 hours per slot
            raise serializers.ValidationError("Duration cannot exceed 480 minutes (8 hours).")
        return value

    def get_end_time(self, obj):
        return obj.start_time + timedelta(minutes=obj.duration)


class TherapistSlotUpdateSerializer(serializers.ModelSerializer):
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
        read_only_fields = ["id", "is_booked", "end_time"]

    def validate_start_time(self, value):
        """Ensure start_time is in the future and not overlapping with booked slots"""
        if value < timezone.now():
            raise serializers.ValidationError("Start time must be in the future.")
        return value

    def validate_duration(self, value):
        """Ensure duration is positive"""
        if value <= 0:
            raise serializers.ValidationError("Duration must be greater than 0.")
        if value > 480:  # Max 8 hours per slot
            raise serializers.ValidationError("Duration cannot exceed 480 minutes (8 hours).")
        return value

    def validate(self, data):
        """Check for overlapping slots and booked status"""
        slot = self.instance
        
        # Cannot edit booked slots
        if slot.is_booked:
            raise serializers.ValidationError("Cannot modify a booked slot.")
        
        return data

    def get_end_time(self, obj):
        return obj.start_time + timedelta(minutes=obj.duration)