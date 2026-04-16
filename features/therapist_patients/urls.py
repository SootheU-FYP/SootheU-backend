from django.urls import path

from .views import PatientsListView, PatientDetailView


urlpatterns = [
    path("", PatientsListView.as_view(), name="therapist-patients-list"),
    path("<int:id>/", PatientDetailView.as_view(), name="therapist-patients-detail"),
]

