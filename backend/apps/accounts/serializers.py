from django.contrib.auth import authenticate
from rest_framework import serializers
from uuid import uuid4

from .models import AccountIdentity, User, normalize_identity_value


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ("email", "password", "phone", "username")
        extra_kwargs = {"username": {"required": False}}

    def create(self, validated_data):
        validated_data["email"] = normalize_identity_value(AccountIdentity.Type.EMAIL, validated_data["email"])
        validated_data.setdefault("username", f"user-{uuid4().hex[:12]}")
        return User.objects.create_user(**validated_data)

    def validate_email(self, value):
        normalized = normalize_identity_value(AccountIdentity.Type.EMAIL, value)
        if User.objects.filter(email__iexact=normalized).exists():
            raise serializers.ValidationError("该邮箱已注册。")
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
