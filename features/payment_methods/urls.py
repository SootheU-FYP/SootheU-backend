from django.urls import path
from .views import AddPaymentMethodView, ListPaymentMethodsView, RemovePaymentMethodView, CreateSetupIntentView

urlpatterns = [
    path("", ListPaymentMethodsView.as_view(), name="payment-methods-list"),
    path("add/", AddPaymentMethodView.as_view(), name="payment-methods-add"),
    path("<int:method_id>/", RemovePaymentMethodView.as_view(), name="payment-methods-remove"),
    path("setup-intent/", CreateSetupIntentView.as_view(), name="payment-methods-setup-intent"),
]