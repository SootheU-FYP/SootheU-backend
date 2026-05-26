from django.urls import path
from .views import (
    AvailableSlotsByTherapistView,
    AvailableSlotsByAppointmentView,
)

urlpatterns = [
    path(
        "available/therapist/<int:therapist_id>/",
        AvailableSlotsByTherapistView.as_view(),
        name="available-slots-by-therapist",
    ),
    path(
        "available/appointment/<int:appointment_id>/",
        AvailableSlotsByAppointmentView.as_view(),
        name="available-slots-by-appointment",
    ),
]