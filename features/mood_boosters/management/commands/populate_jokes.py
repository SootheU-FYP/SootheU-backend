from django.core.management.base import BaseCommand
from features.mood_boosters.models import Joke


class Command(BaseCommand):
    help = 'Populate database with sample jokes'

    def handle(self, *args, **options):
        sample_jokes = [
            {
                'question': "What's orange and sounds like a parrot?",
                'punchline': 'A carrot!',
                'category': 'food',
            },
            {
                'question': 'Why don\'t scientists trust atoms?',
                'punchline': 'Because they make up everything!',
                'category': 'science',
            },
            {
                'question': 'What did the technician say before the bug fight?',
                'punchline': 'Let debugging begin!',
                'category': 'technology',
            },
            {
                'question': 'Why did the scarecrow win an award?',
                'punchline': 'He was outstanding in his field!',
                'category': 'funny',
            },
            {
                'question': 'What do you call a fish wearing a crown?',
                'punchline': 'A king fish!',
                'category': 'animals',
            },
            {
                'question': 'Why don\'t eggs tell jokes?',
                'punchline': 'They\'d crack each other up!',
                'category': 'funny',
            },
            {
                'question': 'What do you call a bear with no teeth?',
                'punchline': 'A gummy bear!',
                'category': 'animals',
            },
            {
                'question': 'Why did the coffee file a police report?',
                'punchline': 'It got mugged!',
                'category': 'food',
            },
        ]

        created_count = 0
        for joke_data in sample_jokes:
            joke_content = f"{joke_data['question']} {joke_data['punchline']}"
            category = joke_data.get('category', 'neutral')
            if category not in ['neutral', 'chuck', 'knockknock']:
                category = 'neutral'

            joke, created = Joke.objects.get_or_create(
                content=joke_content,
                defaults={
                    'category': category,
                    'source': 'sample_data',
                }
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Created: {joke.content[:50]}...')
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'\nSuccessfully created {created_count} jokes!'
            )
        )
