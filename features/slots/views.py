from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from features.slots.serializers import SlotSerializer
from features.slots.services import SlotService


class AvailableSlotsByTherapistView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, therapist_id):
        slots = SlotService.get_available_slots_by_therapist_id(therapist_id)
        serializer = SlotSerializer(slots, many=True)
        return Response(serializer.data)


class AvailableSlotsByAppointmentView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, appointment_id):
        slots = SlotService.get_available_slots_by_appointment_id(appointment_id)
        serializer = SlotSerializer(slots, many=True)
        return Response(serializer.data)