from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Platform identity; email is the initial real login identifier."""
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=32, unique=True, null=True, blank=True)
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

