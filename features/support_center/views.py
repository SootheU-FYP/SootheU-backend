from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from core.exceptions import ClientOnlyException
from .models import FAQ, Feedback
from .serializers import FAQSerializer, FeedbackSerializer
from .services import FAQService, FeedbackService


class FAQViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for FAQs"""
    
    queryset = FAQ.objects.filter(is_active=True)
    serializer_class = FAQSerializer
    permission_classes = [AllowAny]
    
    def list(self, request, *args, **kwargs):
        """List FAQs with optional category filter"""
        category = request.query_params.get('category', 'all')
        queryset = FAQService.get_faqs_by_category(category)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def categories(self, request):
        """Get all FAQ categories"""
        categories = FAQService.get_faq_categories()
        return Response({'categories': categories})


class FeedbackViewSet(viewsets.ModelViewSet):
    """ViewSet for feedback"""
    
    queryset = Feedback.objects.all()
    serializer_class = FeedbackSerializer
    permission_classes = [AllowAny]
    http_method_names = ['get', 'post', 'head', 'options']
    
    def get_queryset(self):
        """Override to only show user's own feedback if authenticated"""
        if self.request.user.is_authenticated:
            return Feedback.objects.filter(user=self.request.user)
        return Feedback.objects.none()
    
    def create(self, request, *args, **kwargs):
        """Create feedback"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        
        return Response(
            {
                'detail': 'Thank you for your feedback! We will get back to you soon.',
                'feedback': serializer.data
            },
            status=status.HTTP_201_CREATED
        )
    
    @action(detail=False, methods=['get'])
    def my_feedback(self, request):
        """Get current user's feedback"""
        if not request.user.is_authenticated:
            return Response(
                {'detail': 'Authentication required'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        feedback = FeedbackService.get_user_feedback(request.user)
        serializer = self.get_serializer(feedback, many=True)
        return Response(serializer.data)
