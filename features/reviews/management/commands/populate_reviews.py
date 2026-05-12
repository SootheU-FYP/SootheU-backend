from django.core.management.base import BaseCommand
from features.reviews.models import Review


class Command(BaseCommand):
    help = 'Populate database with sample reviews'

    def handle(self, *args, **options):
        sample_reviews = [
            {
                'reviewer_name': 'Sarah M.',
                'reviewer_type': 'client',
                'rating': 5,
                'title': 'Life-changing experience',
                'content': 'SootheU has been a game-changer for my mental health journey. The mood tracking feature helped me identify patterns I never noticed before. Highly recommend!',
                'is_featured': True,
                'is_verified': True,
            },
            {
                'reviewer_name': 'Michael R.',
                'reviewer_type': 'client',
                'rating': 5,
                'title': 'About Dr. Watson',
                'content': 'Dr. Watson is incredibly understanding and professional. He helped me work through my anxiety with practical techniques. The online sessions are convenient and effective.',
                'is_featured': True,
                'is_verified': True,
            },
            {
                'reviewer_name': 'Emily K.',
                'reviewer_type': 'client',
                'rating': 4,
                'title': 'Love the daily jokes feature',
                'content': 'It\'s a small thing but really brightens my day. The coping mechanisms section is also very helpful during stressful moments.',
                'is_featured': False,
                'is_verified': True,
            },
            {
                'reviewer_name': 'David L.',
                'reviewer_type': 'client',
                'rating': 5,
                'title': 'Easy to use, genuinely helpful',
                'content': 'As someone who\'s skeptical about online therapy, this platform completely exceeded my expectations. Dr. Park specializes in child psychology but she has been amazing with my teenager. She created a safe space for my son to open up.',
                'is_featured': True,
                'is_verified': True,
            },
            {
                'reviewer_name': 'Jessica T.',
                'reviewer_type': 'client',
                'rating': 5,
                'title': 'The AI chatbot is surprisingly helpful',
                'content': 'When I couldn\'t book an immediate appointment, the AI chatbot provided emergency coping strategies. It\'s not a replacement for real therapy but it is a great supplement. The whole platform needs needs careful attention to well-being and it shows.',
                'is_featured': False,
                'is_verified': True,
            },
            {
                'reviewer_name': 'Chris P.',
                'reviewer_type': 'client',
                'rating': 5,
                'title': 'Best therapy investment',
                'content': 'Booking appointments is seamless, and Dr. Park specializes in child psychology but she has been amazing with my teenager. She created a safe space for my son to open up. Forever grateful.',
                'is_featured': False,
                'is_verified': True,
            },
            {
                'reviewer_name': 'Dr. Alan Watson',
                'reviewer_type': 'therapist',
                'rating': 5,
                'title': 'Great platform to help clients',
                'content': 'As a therapist using SootheU, I appreciate the user-friendly interface and the ability to manage my schedule efficiently. The platform handles all technical aspects so I can focus on helping my clients.',
                'is_featured': True,
                'is_verified': True,
            },
            {
                'reviewer_name': 'Platform Review',
                'reviewer_type': 'platform',
                'rating': 5,
                'title': 'Revolutionizing mental health care',
                'content': 'SootheU combines cutting-edge technology with compassionate therapists to deliver exceptional mental health support. A truly innovative platform.',
                'is_featured': True,
                'is_verified': False,
            },
        ]

        created_count = 0
        for review_data in sample_reviews:
            review, created = Review.objects.get_or_create(
                reviewer_name=review_data['reviewer_name'],
                rating=review_data['rating'],
                defaults={
                    'reviewer_type': review_data['reviewer_type'],
                    'title': review_data.get('title'),
                    'content': review_data['content'],
                    'is_featured': review_data.get('is_featured', False),
                    'is_verified': review_data.get('is_verified', False),
                }
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Created Review: {review.reviewer_name} - {review.rating}★'
                    )
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'\nSuccessfully created {created_count} reviews!'
            )
        )
