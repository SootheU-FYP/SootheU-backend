from django.urls import path
from .views import (
    ReserveAppointmentView,
    SubmitIntakeView,
    AppointmentDetailView,
    AppointmentListByStatusView,
    RescheduleProposeView,
    RescheduleConfirmView,
    CancelAppointmentView,
)

urlpatterns = [
    path("reserve/", ReserveAppointmentView.as_view(), name="reserve-appointment"),
    path("<int:appointment_id>/intake/", SubmitIntakeView.as_view(), name="submit-intake"),
    path("<int:appointment_id>/", AppointmentDetailView.as_view(), name="appointment-detail"),
    path("", AppointmentListByStatusView.as_view(), name="appointments-list"),
    path("<int:appointment_id>/reschedule/propose/", RescheduleProposeView.as_view(), name="appointments-reschedule-propose"),
    path("<int:appointment_id>/reschedule/confirm/", RescheduleConfirmView.as_view(), name="appointments-reschedule-confirm"),
    path("<int:appointment_id>/cancel/", CancelAppointmentView.as_view(), name="appointments-cancel"),
]