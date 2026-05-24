from django.urls import path
from .views import (
    RegisterView,
    LoginView,
    RefreshView,
    SendOTPView,
    VerifyOTPView,
    ConsentView,
    ConsentPolicyView,
    DashboardView,
    CurrentUserView,
)

urlpatterns = [
    path("register/", RegisterView.as_view(), name="user-register"),
    path("login/", LoginView.as_view(), name="user-login"),
    path("refresh/", RefreshView.as_view(), name="token-refresh"),
    path("otp/send/", SendOTPView.as_view(), name="send-otp"),
    path("otp/verify/", VerifyOTPView.as_view(), name="verify-otp"),
    path("consent/", ConsentView.as_view(), name="user-consent"),
    path("consent/policies/", ConsentPolicyView.as_view(), name="consent-policies"),
    path("dashboard/", DashboardView.as_view(), name="user-dashboard"),
    path("auth/me/", CurrentUserView.as_view(), name="current-user"),
]