from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth import get_user_model

User = get_user_model()


class Review(models.Model):
    """User reviews/testimonials"""
    
    REVIEWER_TYPE_CHOICES = [
        ('client', 'Client Review'),
        ('therapist', 'Therapist Review'),
        ('platform', 'Platform Review'),
    ]
    
    reviewer_name = models.CharField(max_length=255)
    reviewer_email = models.EmailField(null=True, blank=True)
    reviewer_type = models.CharField(max_length=50, choices=REVIEWER_TYPE_CHOICES, default='client')
    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Rating from 1 to 5"
    )
    title = models.CharField(max_length=255, null=True, blank=True)
    content = models.TextField()
    is_verified = models.BooleanField(default=False, help_text="Verified review from actual user")
    is_featured = models.BooleanField(default=False, help_text="Display prominently")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-is_featured', '-created_at']
        verbose_name = 'Review'
        verbose_name_plural = 'Reviews'
    
    def __str__(self):
        return f"{self.reviewer_name} - {self.rating}★"
    
    @staticmethod
    def get_average_rating():
        """Get average rating from all active reviews"""
        from django.db.models import Avg
        avg = Review.objects.filter(is_active=True).aggregate(Avg('rating'))
        return round(avg['rating__avg'], 1) if avg['rating__avg'] else 0
    
    @staticmethod
    def get_rating_count():
        """Get total count of active reviews"""
        return Review.objects.filter(is_active=True).count()
    
    @staticmethod
    def get_rating_breakdown():
        """Get breakdown of ratings"""
        from django.db.models import Count
        breakdown = Review.objects.filter(is_active=True).values('rating').annotate(count=Count('id')).order_by('-rating')
        return breakdown
