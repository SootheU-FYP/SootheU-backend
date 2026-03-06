from django.db import transaction
from django.contrib.auth import authenticate
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User
from features.clients.models import Client
from features.therapists.models import TherapistProfile


class UserService:

    @staticmethod
    @transaction.atomic
    def register_user(validated_data):

        user = User.objects.create_user(**validated_data)

        if user.role == User.Role.CLIENT:
            Client.objects.create(user=user)

        if user.role == User.Role.THERAPIST:
            TherapistProfile.objects.create(user=user)

        return user


    @staticmethod
    def login_user(email, password):
        user = authenticate(email=email, password=password)

        if not user:
            raise AuthenticationFailed("Invalid email or password.")

        refresh = RefreshToken.for_user(user)
        return {
            "user": user,
            "access": str(refresh.access_token),
            "refresh": str(refresh)
        }


    @staticmethod
    def refresh_access_token(refresh_token):
        try:
            refresh = RefreshToken(refresh_token)
            access = refresh.access_token
            return {
                "access": str(access)
            }
        except Exception:
            raise AuthenticationFailed("Invalid or expired refresh token.")