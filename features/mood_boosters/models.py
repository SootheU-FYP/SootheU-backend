from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Joke(models.Model):
    """Jokes/Mood Boosters for clients - generated from pyjokes library"""
    
    CATEGORY_CHOICES = [
        ('neutral', 'Neutral'),
        ('chuck', 'Chuck Norris'),
        ('knockknock', 'Knock-Knock'),
    ]
    
    content = models.TextField(help_text="Full joke content")
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='neutral')
    source = models.CharField(max_length=100, default='pyjokes', help_text="Source of joke (pyjokes library)")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Joke'
        verbose_name_plural = 'Jokes'
    
    def __str__(self):
        return self.content[:50]


class SavedJoke(models.Model):
    """Jokes saved by clients"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='saved_jokes')
    joke = models.ForeignKey(Joke, on_delete=models.CASCADE, related_name='saved_by_users')
    saved_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'joke')
        ordering = ['-saved_at']
        verbose_name = 'Saved Joke'
        verbose_name_plural = 'Saved Jokes'
    
    def __str__(self):
        return f"{self.user.email} saved {self.joke.content[:30]}"
