from django.urls import path
from .views import (
    ReserveAppointmentView,
)

urlpatterns = [
    path("reserve/", ReserveAppointmentView.as_view(), name="reserve-appointment"),
   
]