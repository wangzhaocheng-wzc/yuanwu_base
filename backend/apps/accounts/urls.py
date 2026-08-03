from django.urls import path
from .views import IdentityChallengeView, IdentityVerifyView, LoginView, MeView, RegisterView

urlpatterns = [
    path("register/", RegisterView.as_view(), name="auth-register"),
    path("register", RegisterView.as_view()),
    path("login/", LoginView.as_view(), name="auth-login"),
    path("login", LoginView.as_view()),
    path("me/", MeView.as_view(), name="auth-me"),
    path("me", MeView.as_view()),
    path("identity-challenges/", IdentityChallengeView.as_view(), name="auth-identity-challenge"),
    path("identity-challenges", IdentityChallengeView.as_view()),
    path("identities/verify/", IdentityVerifyView.as_view(), name="auth-identity-verify"),
    path("identities/verify", IdentityVerifyView.as_view()),
]
