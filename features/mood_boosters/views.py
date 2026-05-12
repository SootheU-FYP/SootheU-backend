from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from core.exceptions import ClientOnlyException
from .models import Joke, SavedJoke
from .serializers import JokeSerializer, SavedJokeSerializer, RandomJokeSerializer
from .services import JokeService


class JokeViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for jokes/mood boosters using pyjokes library"""
    
    queryset = Joke.objects.all()
    serializer_class = JokeSerializer
    permission_classes = [IsAuthenticated]
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context
    
    def list(self, request, *args, **kwargs):
        """List all stored/saved jokes with optional category filter"""
        if request.user.role != 'CLIENT':
            raise ClientOnlyException()
        
        category = request.query_params.get('category')
        if category:
            queryset = Joke.objects.filter(category=category)
        else:
            queryset = Joke.objects.all()
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def random(self, request):
        """Get a random joke from pyjokes library"""
        if request.user.role != 'CLIENT':
            raise ClientOnlyException()
        
        category = request.query_params.get('category')
        joke_data = JokeService.get_random_joke(category=category)
        
        serializer = RandomJokeSerializer(joke_data)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def save_random(self, request):
        """Save a random joke or a specific joke text"""
        if request.user.role != 'CLIENT':
            raise ClientOnlyException()
        
        # Get joke content from request or generate new one
        joke_content = request.data.get('content')
        category = request.data.get('category', 'neutral')
        
        if not joke_content:
            # Generate a new random joke if not provided
            joke_data = JokeService.get_random_joke(category=category)
            joke_content = joke_data['content']
            category = joke_data['category']
        
        saved_joke, created = JokeService.save_joke_for_user(request.user, joke_content, category)
        
        status_code = status.HTTP_201_CREATED if created else status.HTTP_200_OK
        message = 'Joke saved' if created else 'Joke already saved'
        
        return Response(
            {'detail': message, 'joke_id': saved_joke.joke.id},
            status=status_code
        )
    
    @action(detail=True, methods=['post'])
    def unsave(self, request, pk=None):
        """Unsave a saved joke"""
        if request.user.role != 'CLIENT':
            raise ClientOnlyException()
        
        try:
            joke = self.get_object()
            unsaved = JokeService.unsave_joke_for_user(request.user, joke.content)
            
            if unsaved:
                return Response(
                    {'detail': 'Joke removed from saved'},
                    status=status.HTTP_200_OK
                )
            
            return Response(
                {'detail': 'Joke was not saved'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Joke.DoesNotExist:
            return Response(
                {'detail': 'Joke not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=False, methods=['get'])
    def saved(self, request):
        """Get all saved jokes for current user"""
        if request.user.role != 'CLIENT':
            raise ClientOnlyException()
        
        saved_jokes = JokeService.get_saved_jokes(request.user)
        serializer = SavedJokeSerializer(saved_jokes, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def categories(self, request):
        """Get all available joke categories"""
        if request.user.role != 'CLIENT':
            raise ClientOnlyException()
        
        categories = [choice[0] for choice in Joke.CATEGORY_CHOICES]
        return Response({'categories': categories})
