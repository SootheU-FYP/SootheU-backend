from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from .models import Review
from .serializers import ReviewSerializer, ReviewStatisticsSerializer
from .services import ReviewService


class ReviewViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for reviews"""
    
    queryset = Review.objects.filter(is_active=True)
    serializer_class = ReviewSerializer
    permission_classes = [AllowAny]
    
    def list(self, request, *args, **kwargs):
        """List all active reviews"""
        reviews = ReviewService.get_all_reviews()
        serializer = self.get_serializer(reviews, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get review statistics"""
        stats = ReviewService.get_review_statistics()
        serializer = ReviewStatisticsSerializer(stats)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def featured(self, request):
        """Get featured reviews"""
        reviews = ReviewService.get_featured_reviews()
        serializer = self.get_serializer(reviews, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_type(self, request):
        """Get reviews by type"""
        reviewer_type = request.query_params.get('type')
        if not reviewer_type:
            return Response(
                {'detail': 'Type parameter required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        reviews = ReviewService.get_reviews_by_type(reviewer_type)
        serializer = self.get_serializer(reviews, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_rating(self, request):
        """Get reviews by rating"""
        rating = request.query_params.get('rating')
        if not rating:
            return Response(
                {'detail': 'Rating parameter required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            rating = int(rating)
            if rating < 1 or rating > 5:
                return Response(
                    {'detail': 'Rating must be between 1 and 5'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except ValueError:
            return Response(
                {'detail': 'Rating must be an integer'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        reviews = ReviewService.get_reviews_by_rating(rating)
        serializer = self.get_serializer(reviews, many=True)
        return Response(serializer.data)
