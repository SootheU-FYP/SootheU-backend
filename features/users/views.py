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
            }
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
            }
        }, status=status.HTTP_200_OK)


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