from django.urls import path

from .views import CalendarMonthlyView, CalendarDateView


urlpatterns = [
    path("", CalendarMonthlyView.as_view(), name="therapist-calendar-month"),
    path("<str:date_str>/", CalendarDateView.as_view(), name="therapist-calendar-date"),
]

