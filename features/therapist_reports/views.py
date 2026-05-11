from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from features.therapists.validators import IsTherapistAccountHolder
from features.therapist_reports.services import TherapistReportsService
from features.therapist_reports.serializers import ReportResponseSerializer

try:
    from drf_spectacular.utils import extend_schema
except Exception:  # pragma: no cover
    def extend_schema(*args, **kwargs):  # type: ignore
        def decorator(func):
            return func

        return decorator


# class ReportsView(APIView):
#     permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

#     @extend_schema(responses={"200": {"type": "array"}})
#     def get(self, request):
#         therapist = request.user.therapist_profile
#         group_by = request.query_params.get("group_by", "week")
#         data = TherapistReportsService.report(
#             therapist=therapist, 
#             group_by=group_by
#             )
#         serializer = ReportPointSerializer(instance=data, many=True)
#         return Response({"group_by": group_by, "data": serializer.data})

class ReportsView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

    def get(self, request):
        try:
            therapist = request.user.therapist_profile
        except Exception:
            return Response(
                {"detail": "Therapist profile not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        group_by = request.query_params.get("group_by", "week").lower()
        valid_groups = {"day", "week", "month", "year"}
        if group_by not in valid_groups:
            return Response(
                {"detail": "group_by must be one of: day, week, month, year"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            points = int(request.query_params.get("points", 12))
        except (TypeError, ValueError):
            return Response(
                {"detail": "points must be an integer"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if points < 1 or points > 365:
            return Response(
                {"detail": "points must be between 1 and 365"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            inactivity_days = int(request.query_params.get("inactivity_days", 60))
        except (TypeError, ValueError):
            return Response(
                {"detail": "inactivity_days must be an integer"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if inactivity_days < 1:
            return Response(
                {"detail": "inactivity_days must be >= 1"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            data = TherapistReportsService.report(
                therapist=therapist,
                group_by=group_by,
                points=points,
                inactivity_days=inactivity_days,
            )
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        serializer = ReportResponseSerializer(instance=data)
        return Response(serializer.data, status=status.HTTP_200_OK)