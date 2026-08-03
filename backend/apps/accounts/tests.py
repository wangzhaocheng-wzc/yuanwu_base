from django.test import override_settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import AccountIdentity, IdentityVerificationChallenge, User


@override_settings(IDENTITY_VERIFICATION_ECHO_CODE=True)
class EmailAuthenticationApiTests(APITestCase):
    def test_registration_does_not_bind_unverified_phone(self):
        registration = self.client.post(
            reverse("auth-register"),
            {
                "email": "no-phone@example.com",
                "password": "secure-pass-2026",
                "phone": "13800138000",
            },
            format="json",
        )

        self.assertEqual(registration.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(email="no-phone@example.com")
        self.assertIsNone(user.phone)
        self.assertFalse(user.identities.filter(identity_type=AccountIdentity.Type.PHONE).exists())

    def test_wrong_verification_code_counts_toward_attempt_limit(self):
        registration = self.client.post(
            reverse("auth-register"),
            {"email": "attempts@example.com", "password": "secure-pass-2026"},
            format="json",
        )

        wrong_code = "999999" if registration.data["debug_code"] != "999999" else "000000"
        verification = self.client.post(
            reverse("auth-identity-verify"),
            {"challenge_id": registration.data["challenge_id"], "code": wrong_code},
            format="json",
        )

        self.assertEqual(verification.status_code, status.HTTP_400_BAD_REQUEST)
        challenge = IdentityVerificationChallenge.objects.get(pk=registration.data["challenge_id"])
        self.assertEqual(challenge.attempts, 1)

    def test_unverified_email_cannot_log_in(self):
        registration = self.client.post(
            reverse("auth-register"),
            {"email": "pending@example.com", "password": "secure-pass-2026"},
            format="json",
        )
        self.assertEqual(registration.status_code, status.HTTP_201_CREATED)

        login = self.client.post(
            reverse("auth-login"),
            {"email": "pending@example.com", "password": "secure-pass-2026"},
            format="json",
        )

        self.assertEqual(login.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("邮箱尚未验证", str(login.data))

    def test_user_registers_verifies_email_and_logs_in(self):
        registration = self.client.post(
            reverse("auth-register"),
            {
                "email": "Learner@Example.com",
                "password": "secure-pass-2026",
                "username": "learner",
            },
            format="json",
        )

        self.assertEqual(registration.status_code, status.HTTP_201_CREATED)
        self.assertTrue(registration.data["verification_required"])
        self.assertIn("debug_code", registration.data)

        verification = self.client.post(
            reverse("auth-identity-verify"),
            {
                "challenge_id": registration.data["challenge_id"],
                "code": registration.data["debug_code"],
            },
            format="json",
        )

        self.assertEqual(verification.status_code, status.HTTP_200_OK)
        self.assertEqual(verification.data["identity"]["value"], "learner@example.com")
        self.assertTrue(verification.data["identity"]["is_verified"])
        self.assertTrue(
            AccountIdentity.objects.filter(
                identity_type=AccountIdentity.Type.EMAIL,
                normalized_value="learner@example.com",
                verified_at__isnull=False,
            ).exists()
        )

        login = self.client.post(
            reverse("auth-login"),
            {"email": "learner@example.com", "password": "secure-pass-2026"},
            format="json",
        )

        self.assertEqual(login.status_code, status.HTTP_200_OK)
        self.assertIn("access", login.data)
        self.assertIn("refresh", login.data)

        refreshed = self.client.post(
            reverse("auth-token-refresh"),
            {"refresh": login.data["refresh"]},
            format="json",
        )
        self.assertEqual(refreshed.status_code, status.HTTP_200_OK)
        self.assertIn("access", refreshed.data)
