from django.db import transaction
from .models import User
from features.clients.models import Client
from features.therapists.models import Therapist

class UserService:

    @staticmethod
    @transaction.atomic
    def register_user(validated_data):

        # Create user using manager (handles password hashing)
        user = User.objects.create_user(**validated_data)

        # If role is CLIENT, create client profile
        if user.role == User.Role.CLIENT:
            Client.objects.create(user=user)

         # If role is THERAPIST, create therapist profile
        if user.role == User.Role.THERAPIST:
            Therapist.objects.create(user=user)

        return user