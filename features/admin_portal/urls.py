from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import AdminDashboardView, FeedbackManagementViewSet, TherapistApprovalViewSet

# Create a router for ViewSets
router = DefaultRouter()
router.register(r'therapists', TherapistApprovalViewSet, basename='therapist-approval')
router.register(r'feedback', FeedbackManagementViewSet, basename='feedback-management')

urlpatterns = [
    # Admin dashboard
    path('', AdminDashboardView.as_view(), name='admin-dashboard'),

    # Include router URLs
    path('', include(router.urls)),
]