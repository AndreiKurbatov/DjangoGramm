import pytest
from django.contrib.auth.models import User
from django.contrib.messages import get_messages
from django.urls import reverse


@pytest.mark.django_db
def test_create_post_view_requires_login(client):
    url = reverse("posts:create_post")
    resp = client.get(url)

    assert resp.status_code == 302
    assert "login" in resp["Location"].lower()


@pytest.mark.django_db
def test_create_post_view_get_renders_template_and_form(client):
    user = User.objects.create_user(username="u", email="u@example.com", password="Test12345!")
    client.force_login(user)

    url = reverse("posts:create_post")
    resp = client.get(url)

    assert resp.status_code == 200
    template_names = [t.name for t in resp.templates if t.name]
    assert "posts/create_post.html" in template_names
    assert "form" in resp.context
    html = resp.content.decode("utf-8")
    assert "New post" in html
    assert 'enctype="multipart/form-data"' in html


@pytest.mark.django_db
def test_create_post_view_post_valid_calls_service_sets_message_and_redirects(client, monkeypatch):
    user = User.objects.create_user(username="u", email="u@example.com", password="Test12345!")
    client.force_login(user)

    import posts.views as posts_views

    class FakeValidForm:
        def __init__(self, *args, **kwargs):
            self.cleaned_data = {
                "description": "hello",
                "tags": "django, testing",
                "images": ["img1", "img2"],
            }

        def is_valid(self):
            return True

    monkeypatch.setattr(posts_views, "PostCreateForm", FakeValidForm)

    called = {}

    def fake_create_post(*, author, description, raw_tags, images):
        called["author_id"] = author.id
        called["description"] = description
        called["raw_tags"] = raw_tags
        called["images"] = images
        return None

    monkeypatch.setattr(posts_views, "create_post", fake_create_post)

    url = reverse("posts:create_post")
    resp = client.post(url, data={"description": "x", "tags": "x"}, follow=False)

    assert resp.status_code == 302
    assert resp["Location"] == reverse("feed:home")

    assert called["author_id"] == user.id
    assert called["description"] == "hello"
    assert called["raw_tags"] == "django, testing"
    assert called["images"] == ["img1", "img2"]

    msgs = [m.message for m in get_messages(resp.wsgi_request)]
    assert "Post created" in msgs


@pytest.mark.django_db
def test_create_post_view_post_invalid_renders_template_and_does_not_call_service(client, monkeypatch):
    user = User.objects.create_user(username="u", email="u@example.com", password="Test12345!")
    client.force_login(user)

    import posts.views as posts_views

    class FakeInvalidForm:
        def __init__(self, *args, **kwargs):
            self.cleaned_data = {}
        def is_valid(self):
            return False

    monkeypatch.setattr(posts_views, "PostCreateForm", FakeInvalidForm)

    called = {"count": 0}

    def fake_create_post(*args, **kwargs):
        called["count"] += 1

    monkeypatch.setattr(posts_views, "create_post", fake_create_post)

    url = reverse("posts:create_post")
    resp = client.post(url, data={"description": ""})

    assert resp.status_code == 200
    template_names = [t.name for t in resp.templates if t.name]
    assert "posts/create_post.html" in template_names

    assert called["count"] == 0
    assert "form" in resp.context