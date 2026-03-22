from django.urls import path
from .views import CreateEmotionRecordView, MoodCountView, MoodChartView

urlpatterns = [
    path("add/", CreateEmotionRecordView.as_view(), name="emotion-add"),
    path("counts/", MoodCountView.as_view(), name="mood-counts"),
    path("chart/", MoodChartView.as_view(), name="mood-chart"),
]