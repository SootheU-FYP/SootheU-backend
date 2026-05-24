from .models import FAQ, Feedback


class FAQService:
    """Service for managing FAQs"""
    
    @staticmethod
    def get_all_faqs():
        """Get all active FAQs"""
        return FAQ.objects.filter(is_active=True)
    
    @staticmethod
    def get_faqs_by_category(category):
        """Get FAQs by category"""
        if category == 'all':
            return FAQ.objects.filter(is_active=True)
        return FAQ.objects.filter(category=category, is_active=True)
    
    @staticmethod
    def get_faq_categories():
        """Get all FAQ categories"""
        return dict(FAQ.CATEGORY_CHOICES)


class FeedbackService:
    """Service for managing feedback"""
    
    @staticmethod
    def create_feedback(name, email, subject, message, feedback_type='feedback', user=None):
        """Create feedback"""
        feedback = Feedback.objects.create(
            user=user,
            name=name,
            email=email,
            subject=subject,
            message=message,
            feedback_type=feedback_type
        )
        return feedback
    
    @staticmethod
    def get_user_feedback(user):
        """Get feedback submitted by a user"""
        return Feedback.objects.filter(user=user)
