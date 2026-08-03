import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework import serializers

from .models import (
    AccountIdentity,
    IdentityVerificationChallenge,
    normalize_identity_value,
)


def create_identity_challenge(*, user, identity_type, value):
    if identity_type not in AccountIdentity.Type.values:
        raise serializers.ValidationError({"type": "不支持的身份类型。"})
    if identity_type == AccountIdentity.Type.GOOGLE:
        raise serializers.ValidationError({"type": "Google 身份必须通过 OAuth 验证。"})

    normalized_value = normalize_identity_value(identity_type, value)
    if identity_type == AccountIdentity.Type.EMAIL and "@" not in normalized_value:
        raise serializers.ValidationError({"value": "请输入有效邮箱。"})
    if identity_type == AccountIdentity.Type.PHONE and not (
        normalized_value.startswith("+86") and len(normalized_value) == 14
    ):
        raise serializers.ValidationError({"value": "请输入有效的中国大陆手机号。"})

    conflict = AccountIdentity.objects.filter(
        identity_type=identity_type,
        normalized_value=normalized_value,
    ).exclude(user=user)
    if conflict.exists():
        raise serializers.ValidationError({"value": "该身份已绑定其他账号，请联系客服处理。"})

    code = f"{secrets.randbelow(1_000_000):06d}"
    challenge = IdentityVerificationChallenge.objects.create(
        user=user,
        identity_type=identity_type,
        normalized_value=normalized_value,
        code_hash=make_password(code),
        expires_at=timezone.now() + timedelta(minutes=10),
    )
    return challenge, code if settings.IDENTITY_VERIFICATION_ECHO_CODE else None


def verify_identity_challenge(*, challenge_id, code, authenticated_user=None):
    invalid_code = False
    with transaction.atomic():
        try:
            challenge = IdentityVerificationChallenge.objects.select_for_update().select_related("user").get(
                pk=challenge_id
            )
        except IdentityVerificationChallenge.DoesNotExist as exc:
            raise serializers.ValidationError({"challenge_id": "验证请求不存在。"}) from exc

        if challenge.used_at:
            raise serializers.ValidationError({"code": "验证码已使用。"})
        if challenge.is_expired:
            raise serializers.ValidationError({"code": "验证码已过期。"})
        if challenge.attempts >= 5:
            raise serializers.ValidationError({"code": "尝试次数过多，请重新获取验证码。"})
        if challenge.identity_type == AccountIdentity.Type.PHONE and authenticated_user != challenge.user:
            raise serializers.ValidationError({"challenge_id": "请使用发起绑定的账号完成验证。"})

        if not check_password(str(code), challenge.code_hash):
            challenge.attempts += 1
            challenge.save(update_fields=("attempts",))
            invalid_code = True
        else:
            now = timezone.now()
            try:
                identity, created = AccountIdentity.objects.get_or_create(
                    identity_type=challenge.identity_type,
                    normalized_value=challenge.normalized_value,
                    defaults={
                        "user": challenge.user,
                        "verified_at": now,
                        "is_primary": not challenge.user.identities.filter(
                            identity_type=challenge.identity_type,
                            verified_at__isnull=False,
                        ).exists(),
                    },
                )
            except IntegrityError as exc:
                raise serializers.ValidationError({"value": "该身份已绑定其他账号，请联系客服处理。"}) from exc

            if not created and identity.user_id != challenge.user_id:
                raise serializers.ValidationError({"value": "该身份已绑定其他账号，请联系客服处理。"})
            if not identity.verified_at:
                identity.verified_at = now
                identity.save(update_fields=("verified_at",))

            if identity.identity_type == AccountIdentity.Type.PHONE:
                challenge.user.phone = identity.normalized_value
                challenge.user.save(update_fields=("phone",))

            challenge.used_at = now
            challenge.save(update_fields=("used_at",))

            from apps.entitlements.services import claim_pending_grants

            claimed_grants = claim_pending_grants(identity=identity)

    if invalid_code:
        raise serializers.ValidationError({"code": "验证码错误。"})
    return identity, claimed_grants
