from django.urls import path

from .views import (
    VisitsTodayView,
    PatientStatsView,
    RevenueView,
    AppointmentsSummaryView,
)


urlpatterns = [
    path("visits-today/", VisitsTodayView.as_view(), name="therapist-visits-today"),
    path("patient-stats/", PatientStatsView.as_view(), name="therapist-patient-stats"),
    path("revenue/", RevenueView.as_view(), name="therapist-revenue"),
    path(
        "appointments-summary/",
        AppointmentsSummaryView.as_view(),
        name="therapist-appointments-summary",
    ),
]

