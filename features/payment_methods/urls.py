from django.urls import path
from .views import AddPaymentMethodView

urlpatterns = [
    path("add/", AddPaymentMethodView.as_view(), name="payment-methods-add"),
]