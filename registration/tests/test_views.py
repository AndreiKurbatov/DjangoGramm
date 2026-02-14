import pytest
from django.contrib.auth.models import User
from django.contrib.messages import get_messages
from django.urls import reverse

from registration.entities import ActivationResult


@pytest.mark.django_db
def test_signup_view_get_renders_template(client):
    url = reverse("registration:signup")
    resp = client.get(url)

    assert resp.status_code == 200
    templates = [t.name for t in resp.templates if t.name]
    assert "registration/signup.html" in templates
    assert "form" in resp.context


@pytest.mark.django_db
def test_signup_view_post_valid_calls_service_sets_message_and_redirects(client, monkeypatch):
    import registration.views as reg_views

    class FakeValidForm:
        def __init__(self, data):
            self.cleaned_data = {"email": "john@example.com", "password": "Test12345!"}
        def is_valid(self):
            return True

    monkeypatch.setattr(reg_views, "SignUpForm", FakeValidForm)

    called = {}

    def fake_activate_profile(email, password, request):
        called["email"] = email
        called["password"] = password
        called["request"] = request
        return None

    monkeypatch.setattr(reg_views, "activate_profile", fake_activate_profile)

    url = reverse("registration:signup")
    resp = client.post(url, data={"email": "x", "password": "y"}, follow=False)

    assert resp.status_code == 302
    assert resp["Location"] == reverse("login")

    assert called["email"] == "john@example.com"
    assert called["password"] == "Test12345!"
    assert called["request"] is not None

    msgs = [m.message for m in get_messages(resp.wsgi_request)]
    assert "Check your email to activate your account." in msgs


@pytest.mark.django_db
def test_signup_view_post_invalid_rerenders_template_and_does_not_call_service(client, monkeypatch):
    import registration.views as reg_views

    class FakeInvalidForm:
        def __init__(self, data):
            self.cleaned_data = {}
        def is_valid(self):
            return False

    monkeypatch.setattr(reg_views, "SignUpForm", FakeInvalidForm)

    called = {"count": 0}

    def fake_activate_profile(*args, **kwargs):
        called["count"] += 1

    monkeypatch.setattr(reg_views, "activate_profile", fake_activate_profile)

    url = reverse("registration:signup")
    resp = client.post(url, data={"email": "", "password": ""})

    assert resp.status_code == 200
    templates = [t.name for t in resp.templates if t.name]
    assert "registration/signup.html" in templates

    assert called["count"] == 0
    assert "form" in resp.context


@pytest.mark.django_db
def test_activate_view_success_logs_in_sets_message_and_redirects(client, monkeypatch):
    import registration.views as reg_views

    user = User.objects.create_user(username="john", email="john@example.com", password="Test12345!")

    monkeypatch.setattr(
        reg_views,
        "activate_user",
        lambda user_id_64, token: ActivationResult(ok=True, user=user),
    )

    login_called = {}

    def fake_login(request, u):
        login_called["called"] = True
        login_called["user_id"] = u.id

    monkeypatch.setattr(reg_views, "login", fake_login)

    url = reverse("registration:activate", kwargs={"user_id_64": "uid", "token": "tok"})
    resp = client.get(url, follow=False)

    assert resp.status_code == 302
    assert resp["Location"] == reverse("profiles:complete_profile")

    assert login_called.get("called") is True
    assert login_called["user_id"] == user.id

    msgs = [m.message for m in get_messages(resp.wsgi_request)]
    assert "Account activated" in msgs


@pytest.mark.django_db
def test_activate_view_failure_sets_error_message_and_redirects_to_login(client, monkeypatch):
    import registration.views as reg_views

    monkeypatch.setattr(
        reg_views,
        "activate_user",
        lambda user_id_64, token: ActivationResult(ok=False, user=None, error="invalid_or_expired_token"),
    )

    url = reverse("registration:activate", kwargs={"user_id_64": "uid", "token": "bad"})
    resp = client.get(url, follow=False)

    assert resp.status_code == 302
    assert resp["Location"] == reverse("login")

    msgs = [m.message for m in get_messages(resp.wsgi_request)]
    assert "Activation link is invalid or expired." in msgs


@pytest.mark.django_db
def test_activate_view_ok_but_missing_user_treated_as_failure(client, monkeypatch):
    import registration.views as reg_views

    monkeypatch.setattr(
        reg_views,
        "activate_user",
        lambda user_id_64, token: ActivationResult(ok=True, user=None, error=None),
    )

    url = reverse("registration:activate", kwargs={"user_id_64": "uid", "token": "tok"})
    resp = client.get(url, follow=False)

    assert resp.status_code == 302
    assert resp["Location"] == reverse("login")

    msgs = [m.message for m in get_messages(resp.wsgi_request)]
    assert "Activation link is invalid or expired." in msgs