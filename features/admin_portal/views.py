from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet

from features.support_center.models import Feedback
from features.therapists.models import TherapistProfile
from features.users.models import User

from .permissions import IsAdminUser
from .serializers import FeedbackManagementSerializer, TherapistApprovalSerializer
from .services import AdminPortalService


class AdminDashboardView(APIView):
    """
    Admin dashboard with overview statistics
    """
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request):
        """
        Get admin dashboard statistics
        """
        service = AdminPortalService()

        stats = {
            'total_users': User.objects.count(),
            'total_therapists': TherapistProfile.objects.count(),
            'pending_therapists': service.get_pending_therapists().count(),
            'total_feedback': Feedback.objects.count(),
            'pending_feedback': Feedback.objects.filter(status='received').count(),
        }

        return Response(stats, status=status.HTTP_200_OK)


class TherapistApprovalViewSet(ModelViewSet):
    """
    ViewSet for therapist approval management
    """
    permission_classes = [IsAuthenticated, IsAdminUser]
    pagination_class = PageNumberPagination
    serializer_class = TherapistApprovalSerializer

    def get_queryset(self):
        """
        Return pending therapists for approval
        """
        service = AdminPortalService()
        return service.get_pending_therapists()

    @action(detail=True, methods=['post'], url_path='decision')
    def decision(self, request, pk=None):
        """
        Approve or reject a therapist.
        body: {"action": "approve"} or {"action": "reject"}
        """
        action = request.data.get('action')
        reason = request.data.get('reason')

        if action not in ['approve', 'reject']:
            return Response(
                {'error': "Action must be 'approve' or 'reject'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            therapist_profile = self.get_object()
            service = AdminPortalService()
            updated_profile = service.review_therapist(
                therapist_profile.id,
                action,
                reason=reason,
            )

            serializer = self.get_serializer(updated_profile)
            return Response(serializer.data, status=status.HTTP_200_OK)

        except TherapistProfile.DoesNotExist:
            return Response(
                {'error': 'Therapist not found'},
                status=status.HTTP_404_NOT_FOUND,
            )
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except Exception as e:
            return Response(
                {'error': 'Unable to process therapist decision.'},
                status=status.HTTP_400_BAD_REQUEST,
            )


class FeedbackManagementViewSet(ModelViewSet):
    """
    ViewSet for feedback management
    """
    permission_classes = [IsAuthenticated, IsAdminUser]
    serializer_class = FeedbackManagementSerializer
    queryset = Feedback.objects.all().order_by('-created_at')

    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        """
        Update feedback status
        """
        try:
            feedback = self.get_object()
            new_status = request.data.get('status')

            if not new_status:
                return Response(
                    {'error': 'Status is required'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            service = AdminPortalService()
            updated_feedback = service.update_feedback_status(feedback.id, new_status)

            serializer = self.get_serializer(updated_feedback)
            return Response(serializer.data, status=status.HTTP_200_OK)

        except Feedback.DoesNotExist:
            return Response(
                {'error': 'Feedback not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )