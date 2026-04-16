from django.urls import path
from .views import JoinSessionView, EndSessionView

urlpatterns = [
    path("<int:session_id>/join/", JoinSessionView.as_view(), name="join-session"),
    path("<int:session_id>/end/", EndSessionView.as_view(), name="end-session"),
]