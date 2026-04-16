from django.urls import path

from .views import MyTherapistProfileView


urlpatterns = [
    path("me/", MyTherapistProfileView.as_view(), name="therapist-profile-me"),
]

