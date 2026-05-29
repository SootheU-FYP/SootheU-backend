from django.urls import reverse
from rest_framework.test import APITestCase

from django.contrib.auth import get_user_model

from features.therapists.models import (
    TherapistProfile,
    Speciality,
    Language,
    TherapistCertificate,
    TherapistAchievement,
    TherapistEducation,
)

User = get_user_model()


# ---------------- PROFILE TEST ----------------
class TherapistProfileTest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            name="Test User",
            email="therapist@test.com",
            password="pass123",
            role="THERAPIST"
        )

        self.profile = TherapistProfile.objects.create(user=self.user)
        self.client.force_authenticate(user=self.user)

        self.url = reverse("therapist-profile-me")

    def test_get_profile(self):
        res = self.client.get(self.url)

        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["id"], self.profile.id)

    def test_update_profile(self):
        payload = {
            "prof_details": "Updated bio",
            "session_charge": 5000,
            "session_duration": 30,
        }

        res = self.client.patch(self.url, payload, format="json")

        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["prof_details"], "Updated bio")


class TherapistProfileListTest(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(
            name="Therapist One",
            email="therapist1@test.com",
            password="pass123",
            role="THERAPIST"
        )
        self.user2 = User.objects.create_user(
            name="Therapist Two",
            email="therapist2@test.com",
            password="pass123",
            role="THERAPIST"
        )

        TherapistProfile.objects.create(user=self.user1, status="active", pmcd_verified=True)
        TherapistProfile.objects.create(user=self.user2, status="active", pmcd_verified=True)
        self.user3 = User.objects.create_user(
            name="Therapist Three",
            email="therapist3@test.com",
            password="pass123",
            role="THERAPIST"
        )
        TherapistProfile.objects.create(user=self.user3, status="inactive", pmcd_verified=False)

        self.url = reverse("therapist-profile-list")
        self.url_all = reverse("therapist-profile-all-list")

    def test_list_public_therapist_profiles(self):
        res = self.client.get(self.url)

        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.data), 2)
        self.assertEqual(res.data[0]["user"]["email"], self.user1.email)

    def test_list_all_therapist_profiles(self):
        res = self.client.get(self.url_all)

        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.data), 3)
        self.assertTrue(any(item["user"]["email"] == self.user3.email for item in res.data))


# ---------------- SPECIALITIES TEST ----------------
class SpecialityTest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            name="Test User",
            email="t@test.com",
            password="pass123",
            role="THERAPIST"
        )

        self.profile = TherapistProfile.objects.create(user=self.user)

        self.s1 = Speciality.objects.create(name="Anxiety")
        self.s2 = Speciality.objects.create(name="Depression")

        self.client.force_authenticate(user=self.user)

        self.url = reverse("therapist-speciality")

    # def test_add_specialities(self):
    #     res = self.client.post(self.url, {
    #         "speciality_ids": [self.s1, self.s2]
    #     })

    #     self.profile.refresh_from_db()

    #     self.assertEqual(res.status_code, 200)
    #     self.assertEqual(self.profile.specialities.count(), 2)
    def test_add_specialities(self):
        # payload = {
        #     "speciality_ids": [self.s1.id, self.s2.id]
        # }


        # res = self.client.post(self.url, payload, format="json")

        # self.assertEqual(res.status_code, 200)

        res1 = self.client.post(self.url, {"name": "Anxiety"}, format="json")
        res2 = self.client.post(self.url, {"name": "Depression"}, format="json")

        self.assertEqual(res1.status_code, 200)
        self.assertEqual(res2.status_code, 200)

        self.profile.refresh_from_db()
        self.assertEqual(self.profile.specialities.count(), 2)


# ---------------- LANGUAGE TEST ----------------
class LanguageTest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            name="Test User",
            email="t2@test.com",
            password="pass123",
            role="THERAPIST"
        )

        self.profile = TherapistProfile.objects.create(user=self.user)

        self.l1 = Language.objects.create(name="English")
        self.l2 = Language.objects.create(name="Urdu")

        self.client.force_authenticate(user=self.user)

        self.url = reverse("therapist-language")

    # def test_add_languages(self):
    #     res = self.client.post(self.url, {
    #         "language_ids": [self.l1, self.l2]
    #     })

    #     self.profile.refresh_from_db()

    #     self.assertEqual(res.status_code, 200)
    #     self.assertEqual(self.profile.languages.count(), 2)
    def test_add_languages(self):
        # payload = {
        #     "language_ids": [self.l1.id, self.l2.id]
        # }

        # res = self.client.post(self.url, payload, format="json")

        # self.assertEqual(res.status_code, 200)

        res1 = self.client.post(self.url, {"name": "English"}, format="json")
        res2 = self.client.post(self.url, {"name": "Urdu"}, format="json")

        self.assertEqual(res1.status_code, 200)
        self.assertEqual(res2.status_code, 200)

        self.profile.refresh_from_db()
        self.assertEqual(self.profile.languages.count(), 2)


# ---------------- CERTIFICATE TEST ----------------
class CertificateTest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            name="Test User",
            email="t3@test.com",
            password="pass123",
            role="THERAPIST"
        )

        self.profile = TherapistProfile.objects.create(user=self.user)

        self.client.force_authenticate(user=self.user)

        self.url = reverse("therapist-certificate")

    def test_create_certificate(self):
        res = self.client.post(self.url, {
            "title": "CBT Certification",
            "issuer": "APA",
            "issued_date": "2022-06-15",
            "expiry_date": "2027-06-15"
        })

        self.assertEqual(res.status_code, 201)
        self.assertEqual(TherapistCertificate.objects.count(), 1)


# ---------------- ACHIEVEMENT TEST ----------------
class AchievementTest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            name="Test User",
            email="t4@test.com",
            password="pass123",
            role="THERAPIST"
        )

        self.profile = TherapistProfile.objects.create(user=self.user)

        self.client.force_authenticate(user=self.user)

        self.url = reverse("therapist-achievement")

    def test_create_achievement(self):
        res = self.client.post(self.url, {
            "title": "Best Therapist Award",
            "description": "Top rated therapist",
            "achieved_date": "2024-03-10"
        })

        self.assertEqual(res.status_code, 201)
        self.assertEqual(TherapistAchievement.objects.count(), 1)


# ---------------- EDUCATION TEST ----------------
class EducationTest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            name="Test User",
            email="t5@test.com",
            password="pass123",
            role="THERAPIST"
        )

        self.profile = TherapistProfile.objects.create(user=self.user)

        self.client.force_authenticate(user=self.user)

        self.url = reverse("therapist-education")

    def test_create_education(self):
        res = self.client.post(self.url, {
            "institution": "University of Lahore",
            "degree": "MS Psychology",
            "field_of_study": "Clinical Psychology",
            "start_year": 2018,
            "end_year": 2020
        })

        self.assertEqual(res.status_code, 201)
        self.assertEqual(TherapistEducation.objects.count(), 1)