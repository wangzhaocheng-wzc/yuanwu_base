from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


def normalize_identity_value(identity_type, value):
    value = (value or "").strip()
    if identity_type == AccountIdentity.Type.EMAIL:
        return value.lower()
    if identity_type == AccountIdentity.Type.PHONE:
        compact = "".join(character for character in value if character.isdigit() or character == "+")
        if compact.startswith("+86"):
            return compact
        if compact.startswith("86") and len(compact) == 13:
            return f"+{compact}"
        if len(compact) == 11:
            return f"+86{compact}"
        return compact
    return value


class User(AbstractUser):
    """Platform identity; email is the initial real login identifier."""
    email = models.EmailField(unique=True)
    display_name = models.CharField(max_length=30, blank=True)
    phone = models.CharField(max_length=32, unique=True, null=True, blank=True)
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]


class AccountIdentity(models.Model):
    class Type(models.TextChoices):
        EMAIL = "email", "邮箱"
        PHONE = "phone", "手机号"
        GOOGLE = "google", "Google"

    user = models.ForeignKey(User, related_name="identities", on_delete=models.CASCADE)
    identity_type = models.CharField(max_length=16, choices=Type.choices)
    normalized_value = models.CharField(max_length=254)
    verified_at = models.DateTimeField(null=True, blank=True)
    is_primary = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("identity_type", "normalized_value"),
                name="unique_account_identity",
            )
        ]

    @property
    def is_verified(self):
        return self.verified_at is not None


class IdentityVerificationChallenge(models.Model):
    user = models.ForeignKey(User, related_name="identity_challenges", on_delete=models.CASCADE)
    identity_type = models.CharField(max_length=16, choices=AccountIdentity.Type.choices)
    normalized_value = models.CharField(max_length=254)
    code_hash = models.CharField(max_length=128)
    expires_at = models.DateTimeField()
    attempts = models.PositiveSmallIntegerField(default=0)
    used_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def is_expired(self):
        return self.expires_at <= timezone.now()
