from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from .serializers import (
    EmotionRecordSerializer,
    MoodCountResponseSerializer,
    MoodChartResponseSerializer,
    EmotionNoteSerializer
)
from .services import EmotionService
from .pagination import EmotionNotePagination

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


class MoodCountView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):

        period = request.query_params.get("period", "weekly")
        group_by = request.query_params.get("group_by", "bucket")

        data = EmotionService.get_mood_counts(
            client=request.user.client_profile,
            period=period,
            group_by=group_by,
        )
        serializer = MoodCountResponseSerializer(data=data)
        serializer.is_valid(raise_exception=True)

        return Response(serializer.data, status=status.HTTP_200_OK)


class MoodChartView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        
        period = request.query_params.get("period", "weekly")

        data = EmotionService.get_mood_chart(
            client=request.user.client_profile,
            period=period,
        )

        serializer = MoodChartResponseSerializer(data=data)
        serializer.is_valid(raise_exception=True)

        return Response(serializer.data, status=status.HTTP_200_OK)
    

class EmotionNotesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        
        emotion = request.query_params.get("emotion")
        period = request.query_params.get("period")

        if not emotion:
            return Response(
                {"error": "emotion is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        queryset = EmotionService.get_notes_queryset(
            client=request.user.client_profile,
            emotion=emotion,
            period=period,
        )

        paginator = EmotionNotePagination()
        paginated_qs = paginator.paginate_queryset(queryset, request)

        serializer = EmotionNoteSerializer(paginated_qs, many=True)

        return paginator.get_paginated_response({
            "emotion": emotion,
            "total_notes": queryset.count(),
            "results": serializer.data
        })