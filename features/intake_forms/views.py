from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from .serializers import OnboardingQuestionnaireSerializer
from .services import OnboardingQuestionnaireService


class OnboardingQuestionnaireView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if request.user.role != request.user.Role.CLIENT:
            return Response(
                {
                    "detail": "Onboarding questionnaire flow is skipped for therapists.",
                    "skipped": True,
                },
                status=status.HTTP_200_OK,
            )

        questionnaire = OnboardingQuestionnaireService.get_questionnaire_for_user(request.user)
        if questionnaire is None:
            return Response({"detail": "No questionnaire found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = OnboardingQuestionnaireSerializer(questionnaire)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        if request.user.role != request.user.Role.CLIENT:
            return Response(
                {
                    "detail": "Onboarding questionnaire flow is skipped for therapists.",
                    "skipped": True,
                },
                status=status.HTTP_200_OK,
            )

        serializer = OnboardingQuestionnaireSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        questionnaire = OnboardingQuestionnaireService.create_or_update_questionnaire(
            request.user,
            serializer.validated_data,
        )
        response_serializer = OnboardingQuestionnaireSerializer(questionnaire)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
