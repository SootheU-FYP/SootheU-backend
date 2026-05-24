from django.core.management.base import BaseCommand
from features.support_center.models import FAQ


class Command(BaseCommand):
    help = 'Populate database with sample FAQs'

    def handle(self, *args, **options):
        sample_faqs = [
            {
                'question': 'How do I book an appointment with a therapist?',
                'answer': 'Navigate to the Appointments section from your dashboard, click on "Book New", and follow the steps to select a therapist, choose a time slot, and confirm your booking. You can filter therapists by specialization and availability.',
                'category': 'appointments',
                'order': 1,
            },
            {
                'question': 'Can I cancel or reschedule my appointment?',
                'answer': 'Yes, you can cancel or reschedule appointments up to 24 hours before the scheduled time. Go to your appointments list, select the appointment, and click on cancel or reschedule. Note that cancellations made less than 24 hours before may incur a fee.',
                'category': 'appointments',
                'order': 2,
            },
            {
                'question': 'Is my data and conversations private?',
                'answer': 'Yes, your data and all conversations are completely private and encrypted. We comply with HIPAA regulations and all healthcare privacy laws. You can review our full privacy policy in your account settings.',
                'category': 'privacy',
                'order': 1,
            },
            {
                'question': 'How does the mood tracking feature work?',
                'answer': 'The mood tracker allows you to log your daily mood and emotions. You can track multiple mood points throughout the day, add notes, and view trends over time. This data is used to personalize your therapy experience.',
                'category': 'features',
                'order': 1,
            },
            {
                'question': 'What payment methods do you accept?',
                'answer': 'We accept all major credit cards (Visa, Mastercard, American Express), PayPal, and bank transfers. All payments are processed securely through Stripe.',
                'category': 'payments',
                'order': 1,
            },
            {
                'question': 'Are the therapists on SootheU licensed professionals?',
                'answer': 'Yes, all therapists on SootheU are licensed mental health professionals (LMHPs, therapists, counselors, or psychologists) with valid licenses in their respective states. We verify all credentials before onboarding.',
                'category': 'therapists',
                'order': 1,
            },
            {
                'question': 'How do I contact customer support?',
                'answer': 'You can contact our support team through the Help & Feedback page, email support@sootheu.com, or use the live chat feature available during business hours (9 AM - 6 PM EST).',
                'category': 'support',
                'order': 1,
            },
        ]

        created_count = 0
        for faq_data in sample_faqs:
            faq, created = FAQ.objects.get_or_create(
                question=faq_data['question'],
                defaults={
                    'answer': faq_data['answer'],
                    'category': faq_data['category'],
                    'order': faq_data['order'],
                }
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Created FAQ: {faq.question[:50]}...')
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'\nSuccessfully created {created_count} FAQs!'
            )
        )
