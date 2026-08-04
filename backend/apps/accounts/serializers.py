import re
from uuid import uuid4

from django.contrib.auth import authenticate
from rest_framework import serializers

from .models import AccountIdentity, User, normalize_identity_value


DISPLAY_NAME_PATTERN = re.compile(r"^[A-Za-z0-9\u3400-\u9fff _-]+$")


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    display_name = serializers.CharField(required=False, allow_blank=True, trim_whitespace=True)
    username = serializers.CharField(required=False, allow_blank=True, write_only=True)

    class Meta:
        model = User
        fields = ("email", "password", "display_name", "username")

    def _message(self, key):
        request = self.context.get("request")
        english = bool(request and request.headers.get("Accept-Language", "").lower().startswith("en"))
        messages = {
            "display_name_invalid": {
                "zh": "昵称仅可包含中英文、数字、空格、下划线和连字符，且不超过30个字符。",
                "en": "Display name can include Chinese or English letters, numbers, spaces, _ and -.",
            },
            "email_registered": {"zh": "该邮箱已注册。", "en": "This email is already registered."},
        }
        return messages[key]["en" if english else "zh"]

    def validate(self, attrs):
        # `username` was exposed by an earlier preview API. Keep it as a
        # compatibility alias while decoupling user-facing names from the
        # Django login identifier.
        display_name = attrs.get("display_name")
        if display_name is None:
            display_name = attrs.get("username", "")
        display_name = display_name.strip()
        if len(display_name) > 30 or (display_name and not DISPLAY_NAME_PATTERN.fullmatch(display_name)):
            raise serializers.ValidationError({"display_name": [self._message("display_name_invalid")]})
        attrs["display_name"] = display_name
        attrs.pop("username", None)
        return attrs

    def create(self, validated_data):
        validated_data["email"] = normalize_identity_value(AccountIdentity.Type.EMAIL, validated_data["email"])
        validated_data["username"] = f"user-{uuid4().hex[:12]}"
        return User.objects.create_user(**validated_data)

    def validate_email(self, value):
        normalized = normalize_identity_value(AccountIdentity.Type.EMAIL, value)
        if User.objects.filter(email__iexact=normalized).exists():
            raise serializers.ValidationError(self._message("email_registered"))
        return normalized


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = normalize_identity_value(AccountIdentity.Type.EMAIL, attrs["email"])
        user = authenticate(username=email, password=attrs["password"])
        if not user:
            raise serializers.ValidationError("邮箱或密码错误。")
        if not user.identities.filter(
            identity_type=AccountIdentity.Type.EMAIL,
            normalized_value=email,
            verified_at__isnull=False,
        ).exists():
            raise serializers.ValidationError("邮箱尚未验证。")
        attrs["user"] = user
        return attrs
