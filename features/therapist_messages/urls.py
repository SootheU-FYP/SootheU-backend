from django.urls import path

from .views import (
    ConversationsView,
    MessageHistoryView,
    SendMessageView,
    UndoMessageView,
)


urlpatterns = [
    path("", ConversationsView.as_view(), name="therapist-conversations"),
    path("history/<int:patient_id>/", MessageHistoryView.as_view(), name="therapist-message-history"),
    path("send/", SendMessageView.as_view(), name="therapist-send-message"),
    path("undo/<int:message_id>/", UndoMessageView.as_view(), name="therapist-undo-message"),
]

