# from django.urls import path

# from .views import (
#     TherapistProfileListView,
#     TherapistProfileAllListView,
#     MyTherapistProfileView,
#     TherapistCertificateView,
#     TherapistAchievementView,
#     TherapistEducationView,
#     TherapistSpecialityView,
#     TherapistLanguageView,
# )

# urlpatterns = [
#     path("", TherapistProfileListView.as_view(), name="therapist-profile-list"),
#     path("all/", TherapistProfileAllListView.as_view(), name="therapist-profile-all-list"),
#     path("me/", MyTherapistProfileView.as_view(), name="therapist-profile-me"),

#     path("certificates/", TherapistCertificateView.as_view(), name="therapist-certificate"),
#     path("achievements/", TherapistAchievementView.as_view(), name="therapist-achievement"),
#     path("educations/", TherapistEducationView.as_view(), name="therapist-education"),
#     path("specialities/", TherapistSpecialityView.as_view(), name="therapist-speciality"),
#     path("languages/", TherapistLanguageView.as_view(), name="therapist-language"),
# ]

from django.urls import path

from .views import (
    TherapistProfileListView,
    TherapistProfileAllListView,
    MyTherapistProfileView,
    TherapistCertificateView,
    TherapistCertificateDetailView,
    TherapistAchievementView,
    TherapistAchievementDetailView,
    TherapistEducationView,
    TherapistEducationDetailView,
    TherapistSpecialityView,
    TherapistLanguageView,
)

urlpatterns = [
    path("", TherapistProfileListView.as_view(), name="therapist-profile-list"),
    path("all/", TherapistProfileAllListView.as_view(), name="therapist-profile-all-list"),
    path("me/", MyTherapistProfileView.as_view(), name="therapist-profile-me"),

    path("certificates/", TherapistCertificateView.as_view(), name="therapist-certificate"),
    path("certificates/<int:pk>/", TherapistCertificateDetailView.as_view(), name="therapist-certificate-detail"),

    path("achievements/", TherapistAchievementView.as_view(), name="therapist-achievement"),
    path("achievements/<int:pk>/", TherapistAchievementDetailView.as_view(), name="therapist-achievement-detail"),

    path("educations/", TherapistEducationView.as_view(), name="therapist-education"),
    path("educations/<int:pk>/", TherapistEducationDetailView.as_view(), name="therapist-education-detail"),

    path("specialities/", TherapistSpecialityView.as_view(), name="therapist-speciality"),
    path("languages/", TherapistLanguageView.as_view(), name="therapist-language"),
]