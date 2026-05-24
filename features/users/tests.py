from unittest.mock import patch

from rest_framework.test import APITestCase

from features.users.models import EmailOTP
from features.intake_forms.models import OnboardingQuestionnaire


class UserAPITestCase(APITestCase):
    def setUp(self):
        self.otp_url = "/api/user/otp/send/"
        self.verify_otp_url = "/api/user/otp/verify/"
        self.register_url = "/api/user/register/"
        self.login_url = "/api/user/login/"
        self.consent_policies_url = "/api/user/consent/policies/"
        self.consent_url = "/api/user/consent/"
        self.dashboard_url = "/api/user/dashboard/"
        self.onboarding_url = "/api/intake-forms/onboarding/"
        self.therapist_visits_url = "/api/therapist/dashboard/visits-today/"

    @patch("features.users.services.EmailService.send_email")
    def test_client_signup_full_flow(self, mock_send_email):
        email = "client@example.com"

        send_response = self.client.post(self.otp_url, {"email": email}, format="json")
        self.assertEqual(send_response.status_code, 200)

        otp = EmailOTP.objects.filter(email__iexact=email).latest("created_at")
        self.assertIsNotNone(otp.code)

        verify_response = self.client.post(self.verify_otp_url, {"email": email, "otp_code": otp.code}, format="json")
        self.assertEqual(verify_response.status_code, 200)

        register_payload = {
            "email": email,
            "name": "Client User",
            "password": "TestPassword123",
            "role": "CLIENT",
            "otp_code": otp.code,
        }
        register_response = self.client.post(self.register_url, register_payload, format="json")
        self.assertEqual(register_response.status_code, 201)
        self.assertEqual(register_response.data["next_step"], "questionnaire")

        access_token = register_response.data["tokens"]["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

        onboarding_payload = {
            "reasons": ["Managing anxiety", "Reducing stress"],
            "sleep_quality": "fair",
            "support_types": ["AI-powered emotional support", "Self-guided tools and exercises"],
            "therapy_experience": "new",
        }
        onboarding_response = self.client.post(self.onboarding_url, onboarding_payload, format="json")
        self.assertEqual(onboarding_response.status_code, 201)
        self.assertTrue(OnboardingQuestionnaire.objects.filter(user__email=email).exists())

        policies_response = self.client.get(self.consent_policies_url)
        self.assertEqual(policies_response.status_code, 200)
        self.assertIn("terms", policies_response.data)

        consent_payload = {
            "terms_accepted": True,
            "privacy_accepted": True,
            "health_disclaimer_accepted": True,
        }
        consent_response = self.client.post(self.consent_url, consent_payload, format="json")
        self.assertEqual(consent_response.status_code, 201)
        self.assertEqual(consent_response.data["next_step"], "dashboard")

        dashboard_response = self.client.get(self.dashboard_url)
        self.assertEqual(dashboard_response.status_code, 200)
        self.assertEqual(dashboard_response.data["user"]["email"], email)

    @patch("features.users.services.EmailService.send_email")
    def test_therapist_signup_skips_questionnaire_and_reaches_dashboard(self, mock_send_email):
        email = "therapist@example.com"

        send_response = self.client.post(self.otp_url, {"email": email}, format="json")
        self.assertEqual(send_response.status_code, 200)

        otp = EmailOTP.objects.filter(email__iexact=email).latest("created_at")
        verify_response = self.client.post(self.verify_otp_url, {"email": email, "otp_code": otp.code}, format="json")
        self.assertEqual(verify_response.status_code, 200)

        register_payload = {
            "email": email,
            "name": "Therapist User",
            "password": "TestPassword123",
            "role": "THERAPIST",
            "otp_code": otp.code,
        }
        register_response = self.client.post(self.register_url, register_payload, format="json")
        self.assertEqual(register_response.status_code, 201)
        self.assertEqual(register_response.data["next_step"], "consent")

        access_token = register_response.data["tokens"]["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

        onboarding_response = self.client.get(self.onboarding_url)
        self.assertEqual(onboarding_response.status_code, 200)
        self.assertTrue(onboarding_response.data.get("skipped", False))

        consent_payload = {
            "terms_accepted": True,
            "privacy_accepted": True,
            "health_disclaimer_accepted": True,
        }
        consent_response = self.client.post(self.consent_url, consent_payload, format="json")
        self.assertEqual(consent_response.status_code, 201)
        self.assertEqual(consent_response.data["next_step"], "therapist_dashboard")

        therapist_dashboard_response = self.client.get(self.therapist_visits_url)
        self.assertEqual(therapist_dashboard_response.status_code, 200)
        self.assertIn("visits_today", therapist_dashboard_response.data)

    @patch("features.users.services.EmailService.send_email")
    def test_login_returns_next_step_for_existing_user(self, mock_send_email):
        email = "returning@example.com"
        send_response = self.client.post(self.otp_url, {"email": email}, format="json")
        self.assertEqual(send_response.status_code, 200)

        otp = EmailOTP.objects.filter(email__iexact=email).latest("created_at")
        self.client.post(self.verify_otp_url, {"email": email, "otp_code": otp.code}, format="json")

        register_payload = {
            "email": email,
            "name": "Returning User",
            "password": "TestPassword123",
            "role": "CLIENT",
            "otp_code": otp.code,
        }
        register_response = self.client.post(self.register_url, register_payload, format="json")
        self.assertEqual(register_response.status_code, 201)

        login_payload = {"email": email, "password": "TestPassword123"}
        login_response = self.client.post(self.login_url, login_payload, format="json")
        self.assertEqual(login_response.status_code, 200)
        self.assertEqual(login_response.data["next_step"], "questionnaire")
