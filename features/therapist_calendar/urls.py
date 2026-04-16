from django.urls import path

from .views import CalendarMonthlyView, CalendarDateView


urlpatterns = [
    path("month", CalendarMonthlyView.as_view(), name="therapist-calendar-month"),
    path("date/<str:date_str>/", CalendarDateView.as_view(), name="therapist-calendar-date"),
]

