from typing import Dict, Any
from django.db import transaction
from rest_framework.exceptions import ValidationError, NotFound
from .models import CopingMechanism


class CopingMechanismService:

    @staticmethod
    def list_by_category(category: str):
        coping_mechanism_query_set = CopingMechanism.objects.all()
        if category:
            coping_mechanism_query_set = coping_mechanism_query_set.filter(category__iexact=category)
            if not coping_mechanism_query_set:
                raise NotFound("Coping Mechanisms for " + category +" is not found")
        return coping_mechanism_query_set

    @staticmethod
    @transaction.atomic
    def create(data: Dict[str, Any]) -> CopingMechanism:

        # Basic validation
        if data.get("duration_sec") is None or data["duration_sec"] <= 0:
            raise ValidationError("duration sec must be a positive integer.")

        coping_mechanism_instance = CopingMechanism.objects.create(**data)
        return coping_mechanism_instance

    @staticmethod
    @transaction.atomic
    def update(id: int, data: Dict[str, Any]) -> CopingMechanism:
        try:
            coping_mechanism_instance = CopingMechanism.objects.get(id=id)
        except CopingMechanism.DoesNotExist:
            raise NotFound("Coping Mechanism not found")
        # Validate duration if provided
        if "duration_sec" in data and (data["duration_sec"] is None or data["duration_sec"] <= 0):
            raise ValidationError("duration_sec must be a positive integer.")

        # Apply fields
        for field in ("category", "label", "duration_sec", "animation", "text"):
            if field in data:
                setattr(coping_mechanism_instance, field, data[field])

        coping_mechanism_instance.save()
        return coping_mechanism_instance

    @staticmethod
    @transaction.atomic
    def delete(id: int) -> None:
        try:
            coping_mechanism_instance = CopingMechanism.objects.get(id=id)
        except CopingMechanism.DoesNotExist:
            raise NotFound("Coping Mechanism not found")
        coping_mechanism_instance.delete()