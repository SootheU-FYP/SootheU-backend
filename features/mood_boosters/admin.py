from django.contrib import admin
from .models import Joke, SavedJoke


@admin.register(Joke)
class JokeAdmin(admin.ModelAdmin):
    list_display = ['content', 'category', 'source', 'created_at']
    list_filter = ['category', 'source', 'created_at']
    search_fields = ['content']
    readonly_fields = ['created_at']


@admin.register(SavedJoke)
class SavedJokeAdmin(admin.ModelAdmin):
    list_display = ['user', 'joke', 'saved_at']
    list_filter = ['saved_at', 'user']
    search_fields = ['user__email', 'joke__content']
    readonly_fields = ['saved_at']
