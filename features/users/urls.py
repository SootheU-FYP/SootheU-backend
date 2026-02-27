from django.urls import path
from .views import RegisterView, LoginView, RefreshView

urlpatterns = [
    path("register/", RegisterView.as_view(), name="user-register"),
    path("login/", LoginView.as_view(), name="user-login"),
    path("refresh/", RefreshView.as_view(), name="token-refresh"),
]