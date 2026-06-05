"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from features.therapist_messages.urls import therapist_urlpatterns, client_urlpatterns
urlpatterns = [
    path('django-admin/', admin.site.urls),
    path("api/user/", include("features.users.urls")),
    path("api/therapist/profile/", include("features.therapists.urls")),
    path(
        "api/therapist/dashboard/",
        include("features.therapist_dashboard.urls"),
    ),
    path(
        "api/therapist/calendar/",
        include("features.therapist_calendar.urls"),
    ),
    path(
        "api/therapist/patients/",
        include("features.therapist_patients.urls"),
    ),
    path(
        "api/therapist/reports/",
        include("features.therapist_reports.urls"),
    ),
    # path(
    #     "api/therapist/messages/",
    #     include("features.therapist_messages.urls"),
    # ),
    # path("api/messages/", include("features.therapist_messages.urls")),  # Client-specific URLs
    path("api/therapist/messages/", include(therapist_urlpatterns)),
    path("api/messages/", include(client_urlpatterns)),
    path("api/appointments/", include("features.appointments.urls")),
    path("api/notifications/", include("features.notifications.urls")),
    path("api/payments/", include("features.payments.urls")),
    path("api/payment-methods/", include("features.payment_methods.urls")),
    path("api/coping-mechanisms/", include("features.coping_mechanisms.urls")),
    path("api/mood-trackers/", include("features.mood_trackers.urls")),
    path("api/appointment-sessions/", include("features.appointment_sessions.urls")),
    path("api/intake-forms/", include("features.intake_forms.urls")),
    path("api/support/", include("features.support_center.urls")),
    path("api/", include("features.mood_boosters.urls")),
    path("api/", include("features.reviews.urls")),
    path("api/admin/", include("features.admin_portal.urls")),
    path("api/slots/", include("features.slots.urls")),
    path("api/chatbot/", include("features.chatbot.urls")),
]



from django.conf import settings
from django.conf.urls.static import static
# Serve uploaded media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
 