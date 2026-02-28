from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from .services import AppointmentService
from .serializers import (
    ReserveAppointmentSerializer,
    AppointmentSerializer,
)


class ReserveAppointmentView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ReserveAppointmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        appointment = AppointmentService.reserve_appointment_slot(
            user=request.user,
            client=request.user.client_profile,
            therapist_id=serializer.validated_data["therapist_id"],
            slot_id=serializer.validated_data["slot_id"],
        )

        response_serializer = AppointmentSerializer(appointment)
        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED,
        )


class SubmitIntakeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, appointment_id):
        appointment = AppointmentService.submit_appointment_intake(
            user=request.user,
            appointment_id=appointment_id,
            intake_data=request.data,
        )

        response_serializer = AppointmentSerializer(appointment)
        return Response(
            response_serializer.data,
            status=status.HTTP_200_OK,
        )


class AppointmentDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, appointment_id):
        appointment = AppointmentService.get_appointment_details(
            user=request.user,
            appointment_id=appointment_id,
        )
        
        response_serializer = AppointmentSerializer(appointment)
        return Response(
            response_serializer.data
        )