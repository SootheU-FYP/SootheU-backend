from django.contrib import admin
from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['reviewer_name', 'rating', 'reviewer_type', 'is_verified', 'is_featured', 'is_active', 'created_at']
    list_filter = ['rating', 'reviewer_type', 'is_verified', 'is_featured', 'is_active', 'created_at']
    search_fields = ['reviewer_name', 'reviewer_email', 'content']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Reviewer Information', {
            'fields': ('reviewer_name', 'reviewer_email', 'reviewer_type')
        }),
        ('Review Content', {
            'fields': ('rating', 'title', 'content')
        }),
        ('Status', {
            'fields': ('is_verified', 'is_featured', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
