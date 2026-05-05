from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from features.therapists.validators import IsTherapistAccountHolder
from features.therapist_reports.services import TherapistReportsService
from features.therapist_reports.serializers import ReportPointSerializer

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
        # therapist = request.user.therapist_profile
        try:
            therapist = request.user.therapist_profile
        except Exception:
            return Response(
                {"detail": "Therapist profile not found"},
                status=404
            )

        group_by = request.query_params.get("group_by", "week")
        valid_groups = {"day", "week", "month", "year"}

        if group_by not in valid_groups:
            return Response(
                {"detail": "Invalid group_by"},
                status=400
            )

        # points = int(request.query_params.get("points", 12))
        try:
            points = int(request.query_params.get("points", 12))
        except (TypeError, ValueError):
            return Response(
                {"detail": "points must be an integer"},
                status=400
            )

        if points < 1 or points > 100:
            return Response(
                {"detail": "points must be between 1 and 100"},
                status=400
            )
        
        # data = TherapistReportsService.report(
        #     therapist=therapist,
        #     group_by=group_by,
        #     points=points
        # )
        try:
            data = TherapistReportsService.report(
                therapist=therapist,
                group_by=group_by,
                points=points
            )
        except Exception as e:
            return Response({
                "error": str(e)
            }, status=500)

        serializer = ReportPointSerializer(instance=data, many=True)

        return Response({
            "group_by": group_by,
            "data": serializer.data
        })