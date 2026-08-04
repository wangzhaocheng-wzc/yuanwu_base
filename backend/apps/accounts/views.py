from django.db import transaction
from rest_framework import generics, permissions, response, status, views
from rest_framework_simplejwt.tokens import RefreshToken
from .models import AccountIdentity
from .serializers import LoginSerializer, RegisterSerializer
from .services import create_identity_challenge, verify_identity_challenge


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        challenge, debug_code = create_identity_challenge(
            user=user,
            identity_type=AccountIdentity.Type.EMAIL,
            value=user.email,
        )
        payload = {
            "id": user.id,
            "email": user.email,
            "verification_required": True,
            "challenge_id": challenge.id,
        }
        if debug_code:
            payload["debug_code"] = debug_code
        return response.Response(payload, status=status.HTTP_201_CREATED)


class LoginView(views.APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        refresh = RefreshToken.for_user(serializer.validated_data["user"])
        return response.Response({"access": str(refresh.access_token), "refresh": str(refresh)})


class MeView(views.APIView):
    def get(self, request):
        identities = [
            {
                "type": item.identity_type,
                "value": item.normalized_value,
                "is_verified": item.is_verified,
                "is_primary": item.is_primary,
            }
            for item in request.user.identities.order_by("identity_type", "created_at")
        ]
        return response.Response(
            {
                "id": request.user.id,
                "email": request.user.email,
                "phone": request.user.phone,
                "is_staff": request.user.is_staff,
                "is_superuser": request.user.is_superuser,
                "identities": identities,
            }
        )


class IdentityChallengeView(views.APIView):
    def post(self, request):
        identity_type = request.data.get("type", "")
        if identity_type != AccountIdentity.Type.PHONE:
            return response.Response(
                {"type": "当前仅支持绑定手机号。"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        challenge, debug_code = create_identity_challenge(
            user=request.user,
            identity_type=identity_type,
            value=request.data.get("value", ""),
        )
        payload = {"challenge_id": challenge.id, "expires_in": 600}
        if debug_code:
            payload["debug_code"] = debug_code
        return response.Response(payload, status=status.HTTP_201_CREATED)


class IdentityVerifyView(views.APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        identity, claimed_grants = verify_identity_challenge(
            challenge_id=request.data.get("challenge_id"),
            code=request.data.get("code", ""),
            authenticated_user=request.user if request.user.is_authenticated else None,
        )
        return response.Response(
            {
                "identity": {
                    "type": identity.identity_type,
                    "value": identity.normalized_value,
                    "is_verified": identity.is_verified,
                },
                "claimed_grants": claimed_grants,
            }
        )
