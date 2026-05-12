from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import FAQViewSet, FeedbackViewSet

router = DefaultRouter()
router.register(r'faq', FAQViewSet, basename='faq')
router.register(r'feedback', FeedbackViewSet, basename='feedback')

urlpatterns = [
    path('', include(router.urls)),
]
