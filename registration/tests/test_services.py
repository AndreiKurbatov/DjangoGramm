import pytest
from django.contrib.auth.models import User
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes

from registration.services import activate_profile, activate_user


@pytest.mark.django_db
def test_activate_profile_creates_inactive_user_and_sends_email(monkeypatch):
    class DummyRequest:
        def build_absolute_uri(self, path):
            return f"http://testserver{path}"

    request = DummyRequest()

    captured = {}

    def fake_reverse(name, kwargs):
        assert name == "registration:activate"
        captured["kwargs"] = kwargs
        return f"/registration/activate/{kwargs['user_id_64']}/{kwargs['token']}/"

    monkeypatch.setattr("registration.services.reverse", fake_reverse)

    monkeypatch.setattr(
        "registration.services.account_activation_token.make_token",
        lambda user: "FAKE_TOKEN",
    )

    sent = {}

    class FakeEmailMessage:
        def __init__(self, subject, body, to):
            sent["subject"] = subject
            sent["body"] = body
            sent["to"] = to

        def send(self):
            sent["send_called"] = True
            return 1

    monkeypatch.setattr("registration.services.EmailMessage", FakeEmailMessage)

    user = activate_profile("john@example.com", "Test12345!", request)

    assert user.pk is not None
    assert user.email == "john@example.com"
    assert user.username == "john@example.com"
    assert user.is_active is False

    assert "kwargs" in captured
    assert captured["kwargs"]["token"] == "FAKE_TOKEN"

    expected_uid = urlsafe_base64_encode(force_bytes(user.pk))
    assert captured["kwargs"]["user_id_64"] == expected_uid

    assert sent.get("send_called") is True
    assert sent["to"] == ["john@example.com"]
    assert "Activate your DjangoGramm account" == sent["subject"]

    assert "http://testserver/registration/activate/" in sent["body"]
    assert expected_uid in sent["body"]
    assert "FAKE_TOKEN" in sent["body"]


@pytest.mark.django_db
def test_activate_user_returns_invalid_uid_for_garbage_uid():
    res = activate_user("!!!notbase64!!!", "whatever")
    assert res.ok is False
    assert res.user is None
    assert res.error == "invalid_uid"


@pytest.mark.django_db
def test_activate_user_returns_user_not_found_for_missing_user():
    missing_user_id = 999999
    uid = urlsafe_base64_encode(force_bytes(missing_user_id))

    res = activate_user(uid, "token")
    assert res.ok is False
    assert res.user is None
    assert res.error == "user_not_found"


@pytest.mark.django_db
def test_activate_user_returns_invalid_or_expired_token(monkeypatch):
    user = User.objects.create_user(
        username="john@example.com",
        email="john@example.com",
        password="Test12345!",
        is_active=False,
    )
    uid = urlsafe_base64_encode(force_bytes(user.pk))

    monkeypatch.setattr(
        "registration.services.account_activation_token.check_token",
        lambda u, t: False,
    )

    res = activate_user(uid, "BAD_TOKEN")
    assert res.ok is False
    assert res.user is None
    assert res.error == "invalid_or_expired_token"

    user.refresh_from_db()
    assert user.is_active is False


@pytest.mark.django_db
def test_activate_user_activates_user_when_token_valid(monkeypatch):
    user = User.objects.create_user(
        username="john@example.com",
        email="john@example.com",
        password="Test12345!",
        is_active=False,
    )
    uid = urlsafe_base64_encode(force_bytes(user.pk))

    monkeypatch.setattr(
        "registration.services.account_activation_token.check_token",
        lambda u, t: True,
    )

    res = activate_user(uid, "GOOD_TOKEN")
    assert res.ok is True
    assert res.error is None
    assert res.user.pk == user.pk

    user.refresh_from_db()
    assert user.is_active is True


@pytest.mark.django_db
def test_activate_user_is_idempotent_if_user_already_active(monkeypatch):
    user = User.objects.create_user(
        username="john@example.com",
        email="john@example.com",
        password="Test12345!",
        is_active=True,
    )
    uid = urlsafe_base64_encode(force_bytes(user.pk))

    monkeypatch.setattr(
        "registration.services.account_activation_token.check_token",
        lambda u, t: True,
    )

    res = activate_user(uid, "GOOD_TOKEN")
    assert res.ok is True
    assert res.user.pk == user.pk

    user.refresh_from_db()
    assert user.is_active is True