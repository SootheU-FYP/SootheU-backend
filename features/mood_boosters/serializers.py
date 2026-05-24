from rest_framework import serializers
from .models import Joke, SavedJoke


class JokeSerializer(serializers.ModelSerializer):
    is_saved = serializers.SerializerMethodField()
    
    class Meta:
        model = Joke
        fields = ['id', 'content', 'category', 'source', 'created_at', 'is_saved']
        read_only_fields = ['id', 'created_at']
    
    def get_is_saved(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return SavedJoke.objects.filter(user=request.user, joke=obj).exists()
        return False


class RandomJokeSerializer(serializers.Serializer):
    """Serializer for random jokes generated on-the-fly"""
    content = serializers.CharField()
    category = serializers.CharField()
    is_saved = serializers.BooleanField(default=False)


class SavedJokeSerializer(serializers.ModelSerializer):
    joke = JokeSerializer(read_only=True)
    
    class Meta:
        model = SavedJoke
        fields = ['id', 'joke', 'saved_at']
        read_only_fields = ['id', 'saved_at']
