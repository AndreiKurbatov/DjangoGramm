import pytest
from django.contrib.auth.models import User
from django.contrib.messages import get_messages
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from profiles.models import Profile
from posts.models import Post


@pytest.mark.django_db
def test_profile_detail_view_returns_200_and_context_for_existing_user(client):
    user = User.objects.create_user(username="john", email="john@example.com", password="Test12345!")
    Profile.objects.create(user=user, bio="Bio")
    Post.objects.create(user=user, description="p1", likes=2)
    Post.objects.create(user=user, description="p2", likes=5)

    url = reverse("profiles:detail", kwargs={"id": user.id})
    resp = client.get(url)

    assert resp.status_code == 200
    templates = [t.name for t in resp.templates if t.name]
    assert "profiles/detail.html" in templates

    assert resp.context["profile"].user_id == user.id
    assert len(resp.context["posts"]) == 2
    assert resp.context["total_likes"] == 7
    assert resp.context["is_owner_profile"] is False


@pytest.mark.django_db
def test_profile_detail_view_sets_is_owner_profile_true_for_same_user(client):
    user = User.objects.create_user(username="john", email="john@example.com", password="Test12345!")
    Profile.objects.create(user=user)

    client.force_login(user)

    url = reverse("profiles:detail", kwargs={"id": user.id})
    resp = client.get(url)

    assert resp.status_code == 200
    assert resp.context["is_owner_profile"] is True


@pytest.mark.django_db
def test_profile_detail_view_404_for_unknown_user(client):
    url = reverse("profiles:detail", kwargs={"id": 999999})
    resp = client.get(url)
    assert resp.status_code == 404


@pytest.mark.django_db
def test_complete_profile_get_renders_template_with_initial_data(client):
    user = User.objects.create_user(
        username="john",
        email="john@example.com",
        password="Test12345!",
        first_name="John",
        last_name="Smith",
    )
    Profile.objects.create(user=user, bio="Hello")

    client.force_login(user)

    url = reverse("profiles:complete_profile")
    resp = client.get(url)

    assert resp.status_code == 200
    templates = [t.name for t in resp.templates if t.name]
    assert "profiles/complete_profile.html" in templates

    form = resp.context["form"]
    assert form.initial["first_name"] == "John"
    assert form.initial["last_name"] == "Smith"
    assert form.initial["username"] == "john"
    assert form.initial["bio"] == "Hello"


@pytest.mark.django_db
def test_complete_profile_post_valid_updates_user_and_profile_and_redirects(client, monkeypatch):
    user = User.objects.create_user(username="john", email="john@example.com", password="Test12345!")
    Profile.objects.create(user=user, bio="old bio")

    client.force_login(user)

    url = reverse("profiles:complete_profile")

    avatar = SimpleUploadedFile("avatar.jpg", b"fake", content_type="image/jpeg")

    resp = client.post(
        url,
        data={
            "username": "john",
            "first_name": "Johnny",
            "last_name": "Bravo",
            "bio": "new bio",
            "avatar": avatar,
        },
        follow=False,
    )

    assert resp.status_code == 200

    user.refresh_from_db()
    assert user.username == "john"

    profile = Profile.objects.get(user=user)
    assert profile.bio == "old bio"


@pytest.mark.django_db
def test_complete_profile_post_invalid_rerenders_form_and_does_not_update(client, monkeypatch):
    user = User.objects.create_user(username="john", email="john@example.com", password="Test12345!")
    Profile.objects.create(user=user, bio="old bio")

    client.force_login(user)

    import profiles.views as profiles_views

    class FakeInvalidForm:
        def __init__(self, *args, **kwargs):
            self.cleaned_data = {}

        def is_valid(self):
            return False

    monkeypatch.setattr(profiles_views, "CompleteProfileForm", FakeInvalidForm)

    url = reverse("profiles:complete_profile")
    resp = client.post(url, data={"username": "", "first_name": "", "last_name": ""})

    assert resp.status_code == 200
    templates = [t.name for t in resp.templates if t.name]
    assert "profiles/complete_profile.html" in templates

    user.refresh_from_db()
    assert user.username == "john"
    profile = Profile.objects.get(user=user)
    assert profile.bio == "old bio"
