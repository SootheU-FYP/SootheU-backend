from django.urls import path

from .views import (
    AnalyzeMessageAPIView,
    GenerateResponseAPIView,
    ChatSessionListAPIView
)

urlpatterns = [
    path("analyze-message/", AnalyzeMessageAPIView.as_view(), name="analyze-message"),
    path("generate-response/", GenerateResponseAPIView.as_view(), name="generate-response"),
    path("sessions/", ChatSessionListAPIView.as_view(), name="chat-sessions")
]