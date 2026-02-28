from django.urls import path
from .views import (
    ReserveAppointmentView,
    SubmitIntakeView,

)

urlpatterns = [
    path("reserve/", ReserveAppointmentView.as_view(), name="reserve-appointment"),
    path("<int:appointment_id>/intake/", SubmitIntakeView.as_view(), name="submit-intake"),

]