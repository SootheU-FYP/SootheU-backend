from django.urls import path
from .views import (
    AvailableSlotsByTherapistView,
    AvailableSlotsByAppointmentView,
    TherapistSlotsView,
    TherapistSlotDetailView,
)

urlpatterns = [
    # Existing endpoints for retrieving available slots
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
    # New endpoints for therapist slot management
    path(
        "therapist/",
        TherapistSlotsView.as_view(),
        name="therapist-slots",
    ),
    path(
        "therapist/<int:slot_id>/",
        TherapistSlotDetailView.as_view(),
        name="therapist-slot-detail",
    ),
]