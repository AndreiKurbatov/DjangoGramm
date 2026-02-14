import pytest
from django.contrib.auth.models import User
from django.urls import reverse

from posts.models import Post


@pytest.mark.django_db
def test_feed_view_returns_200_and_uses_template(client):
    url = reverse("feed:home")
    resp = client.get(url)

    assert resp.status_code == 200
    template_names = [t.name for t in resp.templates if t.name]
    assert "feed/feed.html" in template_names


@pytest.mark.django_db
def test_feed_view_context_contains_posts(client):
    u = User.objects.create_user(username="u1", email="u1@example.com", password="Test12345!")
    p = Post.objects.create(user=u, description="hello", likes=0)

    url = reverse("feed:home")
    resp = client.get(url)

    assert resp.status_code == 200
    assert "posts" in resp.context
    posts = list(resp.context["posts"])
    assert p in posts


@pytest.mark.django_db
def test_feed_view_renders_empty_state_when_no_posts(client):
    url = reverse("feed:home")
    resp = client.get(url)

    assert resp.status_code == 200
    html = resp.content.decode("utf-8")

    assert "Still nothing here" in html
    assert "Follow someone or create your first post." in html


@pytest.mark.django_db
def test_feed_view_renders_post_cards_when_posts_exist(client):
    author = User.objects.create_user(username="author", email="a@example.com", password="Test12345!")
    Post.objects.create(user=author, description="post 1", likes=0)
    Post.objects.create(user=author, description="post 2", likes=0)

    url = reverse("feed:home")
    resp = client.get(url)

    assert resp.status_code == 200
    html = resp.content.decode("utf-8")

    assert "<h1 class=\"feed__title\">Feed</h1>" in html
    assert "author" in html
    assert "Still nothing here" not in html


@pytest.mark.django_db
def test_feed_view_calls_get_feed_posts_with_request_user(client, monkeypatch):
    url = reverse("feed:home")
    called = {"user": None}
    import feed.views as feed_views

    def fake_get_feed_posts(user):
        called["user"] = user
        return Post.objects.none()

    monkeypatch.setattr(feed_views, "get_feed_posts", fake_get_feed_posts)

    resp = client.get(url)

    assert resp.status_code == 200
    assert called["user"] is not None
    assert getattr(called["user"], "is_authenticated", None) is False