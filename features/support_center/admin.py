from django.contrib import admin
from .models import FAQ, Feedback


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ['question', 'category', 'is_active', 'order', 'created_at']
    list_filter = ['category', 'is_active', 'created_at']
    search_fields = ['question', 'answer']
    ordering = ['order', '-created_at']
    fields = ['question', 'answer', 'category', 'order', 'is_active', 'created_at', 'updated_at']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'feedback_type', 'status', 'created_at']
    list_filter = ['feedback_type', 'status', 'created_at']
    search_fields = ['name', 'email', 'subject', 'message']
    readonly_fields = ['created_at', 'updated_at']
    fields = ['user', 'name', 'email', 'subject', 'message', 'feedback_type', 'status', 'created_at', 'updated_at']
