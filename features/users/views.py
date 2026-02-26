from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from .serializers import UserCreateSerializer, UserReadSerializer
from .services import UserService


class RegisterView(APIView):
    permission_classes = [AllowAny] # Allow anyone to access this endpoint without authentication

    def post(self, request):
        serializer = UserCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True) # Automatically raises a 400 error if validation fails, with details in the response with custom exception handler

        user = UserService.register_user(serializer.validated_data)
        response_serializer = UserReadSerializer(user)

        return Response(response_serializer.data, status=status.HTTP_201_CREATED)