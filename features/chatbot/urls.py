from django.urls import path

from .views import (
    AnalyzeMessageAPIView,
    GenerateResponseAPIView
)

urlpatterns = [
    path("analyze-message/", AnalyzeMessageAPIView.as_view(), name="analyze-message"),
    path("generate-response/", GenerateResponseAPIView.as_view(), name="generate-response"),
]