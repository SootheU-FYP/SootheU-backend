# features/payment_methods/urls.py
from django.urls import path
from .views import AddPaymentMethodView, ListPaymentMethodsView

urlpatterns = [
    path("", ListPaymentMethodsView.as_view(), name="payment-methods-list"),
    path("add/", AddPaymentMethodView.as_view(), name="payment-methods-add"),
]