from django.urls import path

from .views import (
    ChatAPIView,
    ChatSessionListAPIView,
    ChatSessionDetailAPIView
)

urlpatterns = [
    path("chat/", ChatAPIView.as_view(), name="chat"),
    path("sessions/", ChatSessionListAPIView.as_view(), name="chat-sessions"),
    path("sessions/<uuid:session_id>/", ChatSessionDetailAPIView.as_view(), name="chat-session-detail")
]