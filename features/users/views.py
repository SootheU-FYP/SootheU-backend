from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import (
    UserCreateSerializer,
    UserReadSerializer,
    LoginSerializer,
    RefreshSerializer,
    SendOTPSerializer,
    VerifyOTPSerializer,
    UserConsentSerializer,
)
from .services import UserService


class RegisterView(APIView):
    permission_classes = [AllowAny] # Allow anyone to access this endpoint without authentication

    def post(self, request):
        serializer = UserCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True) # Automatically raises a 400 error if validation fails, with details in the response with custom exception handler

        user = UserService.register_user(serializer.validated_data)

        # create tokens
        refresh = RefreshToken.for_user(user) # creates both access and refresh tokens, we can use refresh to get the access token
        access = refresh.access_token
        response_serializer = UserReadSerializer(user)

        return Response({
            "user": response_serializer.data,
            "tokens": {
                "access": str(access),
                "refresh": str(refresh)
            },
            "next_step": UserService.determine_next_step(user)
        }, status=status.HTTP_201_CREATED)
    
    
class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        result = UserService.login_user(
            email=serializer.validated_data["email"],
            password=serializer.validated_data["password"],
        )

        user_serializer = UserReadSerializer(result["user"])

        return Response({
            "user": user_serializer.data,
            "tokens": {
                "access": result["access"],
                "refresh": result["refresh"],
            },
            "next_step": UserService.determine_next_step(result["user"])
        }, status=status.HTTP_200_OK)


class SendOTPView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = SendOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        otp = UserService.send_registration_otp(serializer.validated_data["email"])
        response_data = {"detail": "OTP sent to provided email."}

        if settings.DEBUG and otp is not None:
            response_data["otp_code"] = otp.code

        return Response(response_data, status=status.HTTP_200_OK)


class VerifyOTPView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = VerifyOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        UserService.verify_registration_otp(
            email=serializer.validated_data["email"],
            otp_code=serializer.validated_data["otp_code"],
        )
        return Response({"detail": "OTP verified successfully."}, status=status.HTTP_200_OK)


class ConsentView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        consent = getattr(request.user, "consent", None)
        if consent:
            serializer = UserConsentSerializer(consent)
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(
            {
                "terms_accepted": False,
                "privacy_accepted": False,
                "health_disclaimer_accepted": False,
                "accepted_at": None,
            },
            status=status.HTTP_200_OK,
        )

    def post(self, request):
        serializer = UserConsentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        consent = UserService.create_or_update_consent(
            request.user,
            serializer.validated_data,
        )
        response_serializer = UserConsentSerializer(consent)
        return Response(
            {
                **response_serializer.data,
                "next_step": UserService.determine_next_step(request.user),
            },
            status=status.HTTP_201_CREATED,
        )


class ConsentPolicyView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(
            {
                "terms": "I have read and agree to the SootheU Terms of Service, including the acceptable use policy and service limitations.",
                "privacy_policy": "I understand how SootheU collects, uses, and protects my personal information as described in the Privacy Policy.",
                "health_disclaimer": "I understand that SootheU is not a substitute for professional medical advice, diagnosis, or treatment. I will seek immediate help if needed.",
            },
            status=status.HTTP_200_OK,
        )


class DashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        data = UserService.get_dashboard_data(request.user)
        user_serializer = UserReadSerializer(data["user"])
        response = {
            "user": user_serializer.data,
            "consent": data["consent"],
            "latest_mood": data["latest_mood"],
            "next_appointment": data["next_appointment"],
            "coping_tools": data["coping_tools"],
            "daily_joke": data["daily_joke"],
        }
        return Response(response, status=status.HTTP_200_OK)


class RefreshView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RefreshSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        result = UserService.refresh_access_token(
            serializer.validated_data["refresh"]
        )

        return Response({
            "access": result["access"]
        }, status=status.HTTP_200_OK)
    
class CurrentUserView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        serializer = UserReadSerializer(request.user)

        return Response(serializer.data)