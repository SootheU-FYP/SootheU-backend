from django.urls import path

from .views import (
    MyTherapistProfileView,
    TherapistCertificateView,
    TherapistAchievementView,
    TherapistEducationView,
    TherapistSpecialityView,
    TherapistLanguageView
)

urlpatterns = [
    path("me/", MyTherapistProfileView.as_view(), name="therapist-profile-me"),

    path("certificates/", TherapistCertificateView.as_view()),
    path("achievements/", TherapistAchievementView.as_view()),
    path("educations/", TherapistEducationView.as_view()),
    path("specialities/", TherapistSpecialityView.as_view()),
    path("languages/", TherapistLanguageView.as_view()),
]

