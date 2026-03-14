from django.urls import path
from .views import (
    ReserveAppointmentView,
    SubmitIntakeView,
    AppointmentDetailView,
    AppointmentListByStatusView,
 
)

urlpatterns = [
    path("reserve/", ReserveAppointmentView.as_view(), name="reserve-appointment"),
    path("<int:appointment_id>/intake/", SubmitIntakeView.as_view(), name="submit-intake"),
    path("<int:appointment_id>/", AppointmentDetailView.as_view(), name="appointment-detail"),
    path("", AppointmentListByStatusView.as_view(), name="appointments-list"),
    
]