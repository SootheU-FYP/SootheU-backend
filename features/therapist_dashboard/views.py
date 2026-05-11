# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework.permissions import IsAuthenticated

# from features.therapists.validators import IsTherapistAccountHolder
# from .services import TherapistDashboardService

# try:
#     from drf_spectacular.utils import extend_schema
# except Exception:  # pragma: no cover
#     def extend_schema(*args, **kwargs):  # type: ignore
#         def decorator(func):
#             return func

#         return decorator


# class VisitsTodayView(APIView):
#     permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

#     @extend_schema(responses={"200": {"type": "object"}})
#     def get(self, request):
#         therapist = request.user.therapist_profile
#         visits_today = TherapistDashboardService.visits_today(therapist=therapist)
#         return Response({"visits_today": visits_today})


# class PatientStatsView(APIView):
#     permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

#     @extend_schema(responses={"200": {"type": "object"}})
#     def get(self, request):
#         therapist = request.user.therapist_profile
#         data = TherapistDashboardService.patient_stats(therapist=therapist)
#         return Response(data)


# class RevenueView(APIView):
#     permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

#     @extend_schema(responses={"200": {"type": "array"}})
#     def get(self, request):
#         therapist = request.user.therapist_profile
#         period = request.query_params.get("period", "weekly")
#         data = TherapistDashboardService.revenue(therapist=therapist, period=period)
#         return Response({"period": period, "data": data})


# class AppointmentsSummaryView(APIView):
#     permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

#     @extend_schema(responses={"200": {"type": "object"}})
#     def get(self, request):
#         therapist = request.user.therapist_profile
#         data = TherapistDashboardService.appointment_summary(therapist=therapist)
#         return Response(data)


from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from features.therapists.validators import IsTherapistAccountHolder

from .serializers import DashboardOverviewSerializer
from .services import TherapistDashboardService


class DashboardOverviewView(APIView):
    permission_classes = [IsAuthenticated, IsTherapistAccountHolder]

    def get(self, request):

        therapist = request.user.therapist_profile

        data = TherapistDashboardService.dashboard_overview(
            therapist=therapist
        )

        serializer = DashboardOverviewSerializer(data)

        return Response(serializer.data)