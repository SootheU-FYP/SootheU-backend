from django.urls import path
from .views import OnboardingQuestionnaireView

urlpatterns = [
    path("onboarding/", OnboardingQuestionnaireView.as_view(), name="onboarding-questionnaire"),
]
