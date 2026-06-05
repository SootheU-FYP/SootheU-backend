from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from features.slots.serializers import (
    SlotSerializer,
    TherapistSlotCreateSerializer,
    TherapistSlotUpdateSerializer,
)
from features.slots.services import SlotService
from features.slots.models import Slot
from features.therapists.models import TherapistProfile
from rest_framework.exceptions import PermissionDenied, ValidationError


class IsTherapist(IsAuthenticated):
    """Custom permission to check if user is a therapist"""
    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        # Check if user is therapist type
        return request.user.role == 'THERAPIST'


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


class TherapistSlotsView(APIView):
    """
    API endpoint for therapists to manage their availability slots.
    GET: Retrieve all future slots for the logged-in therapist
    POST: Create a new availability slot
    """
    permission_classes = [IsTherapist]

    def get(self, request):
        """Get all future slots for the logged-in therapist"""
        try:
            therapist_profile = TherapistProfile.objects.get(user=request.user)
        except TherapistProfile.DoesNotExist:
            return Response(
                {"error": "Therapist profile not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        slots = SlotService.get_therapist_future_slots(therapist_profile)
        serializer = SlotSerializer(slots, many=True)
        return Response(serializer.data)

    def post(self, request):
        """Create a new availability slot"""
        try:
            therapist_profile = TherapistProfile.objects.get(user=request.user)
        except TherapistProfile.DoesNotExist:
            return Response(
                {"error": "Therapist profile not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = TherapistSlotCreateSerializer(data=request.data)
        if serializer.is_valid():
            try:
                slot = SlotService.create_therapist_slot(
                    therapist=therapist_profile,
                    start_time=serializer.validated_data['start_time'],
                    duration=serializer.validated_data['duration']
                )
                return Response(
                    SlotSerializer(slot).data,
                    status=status.HTTP_201_CREATED
                )
            except ValidationError as e:
                return Response(
                    {"error": str(e.detail[0]) if hasattr(e, 'detail') else str(e)},
                    status=status.HTTP_400_BAD_REQUEST
                )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class TherapistSlotDetailView(APIView):
    """
    API endpoint for therapists to manage individual slots.
    PUT: Update an availability slot
    DELETE: Delete an availability slot
    """
    permission_classes = [IsTherapist]

    def get_therapist_slot(self, request, slot_id):
        """Verify slot belongs to the logged-in therapist"""
        try:
            therapist_profile = TherapistProfile.objects.get(user=request.user)
            slot = Slot.objects.get(id=slot_id, therapist=therapist_profile)
            return slot, therapist_profile
        except TherapistProfile.DoesNotExist:
            raise PermissionDenied("Therapist profile not found")
        except Slot.DoesNotExist:
            raise PermissionDenied("Slot not found or does not belong to this therapist")

    def put(self, request, slot_id):
        """Update an availability slot"""
        try:
            slot, therapist_profile = self.get_therapist_slot(request, slot_id)
        except PermissionDenied as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = TherapistSlotUpdateSerializer(slot, data=request.data, partial=True)
        if serializer.is_valid():
            try:
                updated_slot = SlotService.update_therapist_slot(
                    slot=slot,
                    start_time=serializer.validated_data.get('start_time'),
                    duration=serializer.validated_data.get('duration')
                )
                return Response(
                    SlotSerializer(updated_slot).data,
                    status=status.HTTP_200_OK
                )
            except ValidationError as e:
                return Response(
                    {"error": str(e.detail[0]) if hasattr(e, 'detail') else str(e)},
                    status=status.HTTP_400_BAD_REQUEST
                )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, slot_id):
        """Delete an availability slot"""
        try:
            slot, therapist_profile = self.get_therapist_slot(request, slot_id)
        except PermissionDenied as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_404_NOT_FOUND
            )
        
        try:
            SlotService.delete_therapist_slot(slot)
            return Response(status=status.HTTP_204_NO_CONTENT)
        except ValidationError as e:
            return Response(
                {"error": str(e.detail[0]) if hasattr(e, 'detail') else str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )