import logging
from django.db import transaction
from django.db.utils import IntegrityError
from rest_framework.exceptions import ValidationError, APIException, PermissionDenied
from rest_framework import status
import stripe

from features.users.models import User

from .models import PaymentMethod
from features.payments.services.stripe_services import StripeService

logger = logging.getLogger(__name__)

class PaymentMethodService:

    @staticmethod
    @transaction.atomic
    def add_payment_method(*, user, stripe_payment_method_id: str, set_default: bool = False) -> PaymentMethod:

        if(user.role != User.Role.CLIENT):
            raise PermissionDenied("Only clients can add payment methods.")

        if not stripe_payment_method_id:
            raise ValidationError("Stripe Payment Method ID is required.")
        
        client = user.client_profile
        # Ensure the customer exists in Stripe
        try:
            if not client.stripe_customer_id:
                client.stripe_customer_id = StripeService.create_customer(client)
                client.save(update_fields=["stripe_customer_id"])
        except stripe.error.StripeError as error:
            logger.error(f"Stripe error while creating customer: {str(error)}")
            raise APIException(f"Stripe error: {str(error)}", code=status.HTTP_503_SERVICE_UNAVAILABLE)
        
        # Attach payment method to Stripe customer and retrieve details
        try:
            StripeService.attach_payment_method(client.stripe_customer_id, stripe_payment_method_id)
            stripe_pm = StripeService.retrieve_payment_method(stripe_payment_method_id)
        except stripe.error.StripeError as error:
            logger.error(f"Stripe error while attaching/retrieving payment method: {str(error)}")
            raise ValidationError(f"Stripe error: {str(error)}")
        
        # Avoid duplicates: if we already saved same stripe_payment_method_id, just return it
        existing = PaymentMethod.objects.filter(stripe_payment_method_id=stripe_payment_method_id, client=client).first()
        if existing:
            # Optionally update is_active/brand/last4 if changed
            existing.brand = getattr(stripe_pm, "card", {}).get("brand", existing.brand)
            existing.last4 = getattr(stripe_pm, "card", {}).get("last4", existing.last4)
            existing.exp_month = getattr(stripe_pm, "card", {}).get("exp_month", existing.exp_month)
            existing.exp_year = getattr(stripe_pm, "card", {}).get("exp_year", existing.exp_year)
            existing.is_active = True
            existing.save(update_fields=["brand", "last4", "exp_month", "exp_year", "is_active"])
            # Optionally set default below
            pm = existing
        else:
            try:
                pm = PaymentMethod.objects.create(
                    client=client,
                    stripe_payment_method_id=stripe_payment_method_id,
                    brand=stripe_pm.card.brand if hasattr(stripe_pm, "card") else None,
                    last4=stripe_pm.card.last4 if hasattr(stripe_pm, "card") else None,
                    exp_month=stripe_pm.card.exp_month if hasattr(stripe_pm, "card") else None,
                    exp_year=stripe_pm.card.exp_year if hasattr(stripe_pm, "card") else None,
                )
            except IntegrityError:
                logger.exception("Integrity error creating PaymentMethod")
                raise APIException("Could not save payment method.")

        # Manage default payment method flag
        if set_default:
            PaymentMethod.objects.filter(client=client, is_default=True).update(is_default=False)
            pm.is_default = True
            pm.save(update_fields=["is_default"])

        return pm
    
    @staticmethod
    def list_payment_methods(*, user):
        if(user.role != user.Role.CLIENT):
            raise PermissionDenied("Only clients can view payment methods.")
        client = user.client_profile
        return PaymentMethod.objects.filter(client=client, is_active=True).order_by("-is_default", "-created_at")
    

    """
        Soft-disable a payment method
    """
    @staticmethod
    @transaction.atomic
    def remove_payment_method(*, user, method_id):
        if(user.role != User.Role.CLIENT):
            raise PermissionDenied("Only clients can remove its own payment methods.")
        
        client = user.client_profile
        try:
            pm = PaymentMethod.objects.get(id=method_id, client=client)
        except PaymentMethod.DoesNotExist:
            raise ValidationError({"detail": "Payment method not found."})
        
        if pm.client != client:
            raise PermissionDenied("You do not have permission to remove this payment method.")
        
        # If it is default, prevent deletion unless another default exists or mark another as default
        if pm.is_default:
            # Try to assign another default if available
            other = PaymentMethod.objects.filter(client=client, is_active=True).exclude(id=pm.id).first()
            if other:
                other.is_default = True
                other.save(update_fields=["is_default"])
            else:
                raise ValidationError({"detail": "Cannot remove the only default payment method."})

        # Soft disable
        pm.is_active = False
        pm.is_default = False
        pm.save(update_fields=["is_active", "is_default"])

        # Optionally detach from Stripe in background
        try:
            StripeService.detach_payment_method(pm.stripe_payment_method_id)
        except stripe.error.StripeError:
            logger.exception("Failed to detach payment method from Stripe; continuing with local deactivation")

        return pm