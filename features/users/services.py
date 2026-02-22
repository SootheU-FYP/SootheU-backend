from django.db import transaction
from .models import User

class UserService:

    @staticmethod
    @transaction.atomic
    def register_user(validated_data):

        # You could add extra rules here later alishba that are needed during user registration
        # - send email verification
        # - trigger onboarding flow

        user = User.objects.create_user(**validated_data)

        return user