from django.contrib.auth.models import User
from django.core.mail import EmailMessage
from django.urls import reverse
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode

from registration.entities import ActivationResult
from registration.tokens import account_activation_token


def activate_profile(email: str, password: str, request) -> User:
    user = User.objects.create_user(
        username=email,
        email=email,
        password=password,
        is_active=False,
    )

    user_id_64 = urlsafe_base64_encode(force_bytes(user.pk))
    token = account_activation_token.make_token(user)

    activate_path = reverse(
        "registration:activate",
        kwargs={"user_id_64": user_id_64, "token": token},
    )
    activate_url = request.build_absolute_uri(activate_path)

    subject = "Activate your DjangoGramm account"
    body = f"Click to activate your account: {activate_url}"

    EmailMessage(subject, body, to=[email]).send()

    return user

def activate_user(user_id_64: str, token: str) -> ActivationResult:
    try:
        user_id = force_str(urlsafe_base64_decode(user_id_64))
    except (ValueError, TypeError, UnicodeDecodeError):
        return ActivationResult(ok=False, error="invalid_uid")

    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return ActivationResult(ok=False, error="user_not_found")

    if not account_activation_token.check_token(user, token):
        return ActivationResult(ok=False, error="invalid_or_expired_token")

    if not user.is_active:
        user.is_active = True
        user.save(update_fields=["is_active"])

    return ActivationResult(ok=True, user=user)