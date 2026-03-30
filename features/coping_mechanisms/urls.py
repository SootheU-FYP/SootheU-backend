from django.urls import path
from .views import CopingListCreateView, CopingDetailView

urlpatterns = [
    path("", CopingListCreateView.as_view(), name="coping-list-create"),
    path("<int:id>/", CopingDetailView.as_view(), name="coping-detail"),
]