from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class FAQ(models.Model):
    """Frequently Asked Questions"""
    
    CATEGORY_CHOICES = [
        ('all', 'All Questions'),
        ('appointments', 'Appointments'),
        ('features', 'Features'),
        ('privacy', 'Privacy'),
        ('payments', 'Payments'),
        ('therapists', 'Therapists'),
        ('support', 'Support'),
    ]
    
    question = models.CharField(max_length=500)
    answer = models.TextField()
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='all')
    order = models.PositiveIntegerField(default=0, help_text="Order to display FAQs")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['order', '-created_at']
        verbose_name = 'FAQ'
        verbose_name_plural = 'FAQs'
    
    def __str__(self):
        return self.question[:50]


class Feedback(models.Model):
    """Feedback from users"""
    
    FEEDBACK_TYPE_CHOICES = [
        ('feedback', 'Feedback'),
        ('bug_report', 'Bug Report'),
        ('feature_request', 'Feature Request'),
        ('help_request', 'Help Request'),
    ]
    
    STATUS_CHOICES = [
        ('received', 'Received'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='feedback_submissions', null=True, blank=True)
    name = models.CharField(max_length=255)
    email = models.EmailField()
    subject = models.CharField(max_length=500)
    message = models.TextField()
    feedback_type = models.CharField(max_length=50, choices=FEEDBACK_TYPE_CHOICES, default='feedback')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='received')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Feedback'
        verbose_name_plural = 'Feedback'
    
    def __str__(self):
        return f"{self.name} - {self.subject[:30]}"
