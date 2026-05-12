import pyjokes
from .models import Joke, SavedJoke


class JokeService:
    """Service for managing jokes using pyjokes library"""
    
    # Mapping pyjokes categories
    PYJOKES_CATEGORIES = {
        'neutral': 'neutral',
        'chuck': 'chuck',
        'knockknock': 'knockknock',
    }
    
    @staticmethod
    def get_random_joke(category=None):
        """Get a random joke from pyjokes library"""
        try:
            if category and category in JokeService.PYJOKES_CATEGORIES:
                pyjokes_category = JokeService.PYJOKES_CATEGORIES[category]
                joke_text = pyjokes.get_joke(category=pyjokes_category)
            else:
                # Get from all categories
                joke_text = pyjokes.get_joke()
            
            # Detect category from result if not specified
            if not category:
                if 'Chuck Norris' in joke_text:
                    category = 'chuck'
                elif 'knock knock' in joke_text.lower():
                    category = 'knockknock'
                else:
                    category = 'neutral'
            
            return {
                'content': joke_text,
                'category': category,
                'is_saved': False
            }
        except Exception as e:
            return {
                'content': 'Why did the programmer go broke? Because he used up all his cache!',
                'category': 'neutral',
                'is_saved': False
            }
    
    @staticmethod
    def get_jokes_by_category(category):
        """Get stored jokes by category"""
        return Joke.objects.filter(category=category)
    
    @staticmethod
    def save_joke_for_user(user, joke_content, category='neutral'):
        """Save a joke for a user"""
        # First, create or get the joke in database
        joke, created = Joke.objects.get_or_create(
            content=joke_content,
            defaults={
                'category': category,
                'source': 'pyjokes'
            }
        )
        
        # Then save user's preference
        saved_joke, is_new = SavedJoke.objects.get_or_create(user=user, joke=joke)
        return saved_joke, is_new
    
    @staticmethod
    def unsave_joke_for_user(user, joke_content):
        """Unsave a joke for a user"""
        try:
            joke = Joke.objects.get(content=joke_content)
            saved_joke = SavedJoke.objects.filter(user=user, joke=joke)
            if saved_joke.exists():
                saved_joke.delete()
                return True
        except Joke.DoesNotExist:
            pass
        return False
    
    @staticmethod
    def get_saved_jokes(user):
        """Get all saved jokes for a user"""
        return SavedJoke.objects.filter(user=user).select_related('joke')
    
    @staticmethod
    def create_joke(content, category='neutral', source='pyjokes'):
        """Create a new joke"""
        joke, created = Joke.objects.get_or_create(
            content=content,
            defaults={
                'category': category,
                'source': source
            }
        )
        return joke
