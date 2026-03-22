from django.urls import path
from .views import CreateEmotionRecordView

urlpatterns = [
    path("add/", CreateEmotionRecordView.as_view(), name="emotion-add"),

]