from .models import Review


class ReviewService:
    """Service for managing reviews"""
    
    @staticmethod
    def get_all_reviews():
        """Get all active reviews"""
        return Review.objects.filter(is_active=True)
    
    @staticmethod
    def get_reviews_by_type(reviewer_type):
        """Get reviews by type"""
        return Review.objects.filter(reviewer_type=reviewer_type, is_active=True)
    
    @staticmethod
    def get_featured_reviews():
        """Get featured reviews"""
        return Review.objects.filter(is_featured=True, is_active=True)
    
    @staticmethod
    def get_reviews_by_rating(rating):
        """Get reviews by rating"""
        return Review.objects.filter(rating=rating, is_active=True)
    
    @staticmethod
    def get_review_statistics():
        """Get review statistics"""
        return {
            'average_rating': Review.get_average_rating(),
            'total_reviews': Review.get_rating_count(),
            'rating_breakdown': list(Review.get_rating_breakdown())
        }
    
    @staticmethod
    def create_review(reviewer_name, reviewer_email, rating, content, reviewer_type='client', title=None):
        """Create a new review"""
        review = Review.objects.create(
            reviewer_name=reviewer_name,
            reviewer_email=reviewer_email,
            rating=rating,
            title=title,
            content=content,
            reviewer_type=reviewer_type
        )
        return review
