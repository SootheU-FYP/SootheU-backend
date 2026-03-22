from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from .serializers import (
    EmotionRecordSerializer,
  
)
from .services import EmotionService


class CreateEmotionRecordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
       
        serializer = EmotionRecordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        record = EmotionService.create_record(
            client=request.user.client_profile,
            data=serializer.validated_data,
        )

        response_serializer = EmotionRecordSerializer(record)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)

