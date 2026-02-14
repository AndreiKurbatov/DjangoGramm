import pytest
from django.contrib.auth.models import User
from django.urls import reverse

from posts.models import Post
from likes.models import PostLike


@pytest.mark.django_db
def test_like_view_requires_login(client):
    author = User.objects.create_user(username="author", email="a@example.com", password="Test12345!")
    post = Post.objects.create(user=author, description="p", likes=0)

    url = reverse("likes:like", kwargs={"post_id": post.post_id})
    resp = client.post(url)

    assert resp.status_code == 302
    assert "login" in resp["Location"].lower()


@pytest.mark.django_db
def test_unlike_view_requires_login(client):
    author = User.objects.create_user(username="author", email="a@example.com", password="Test12345!")
    post = Post.objects.create(user=author, description="p", likes=0)

    url = reverse("likes:unlike", kwargs={"post_id": post.post_id})
    resp = client.post(url)

    assert resp.status_code == 302
    assert "login" in resp["Location"].lower()


@pytest.mark.django_db
def test_like_view_redirects_to_next_if_provided(client):
    author = User.objects.create_user(username="author", email="a@example.com", password="Test12345!")
    liker = User.objects.create_user(username="liker", email="l@example.com", password="Test12345!")
    post = Post.objects.create(user=author, description="p", likes=0)

    client.force_login(liker)

    url = reverse("likes:like", kwargs={"post_id": post.post_id})
    resp = client.post(url, data={"next": "/feed/"})

    assert resp.status_code == 302
    assert resp["Location"] == "/feed/"


@pytest.mark.django_db
def test_like_view_redirects_to_referer_when_next_missing(client):
    author = User.objects.create_user(username="author", email="a@example.com", password="Test12345!")
    liker = User.objects.create_user(username="liker", email="l@example.com", password="Test12345!")
    post = Post.objects.create(user=author, description="p", likes=0)

    client.force_login(liker)

    url = reverse("likes:like", kwargs={"post_id": post.post_id})
    resp = client.post(url, HTTP_REFERER="/profile/author/")

    assert resp.status_code == 302
    assert resp["Location"] == "/profile/author/"


@pytest.mark.django_db
def test_like_view_falls_back_to_root_if_no_next_and_no_referer(client):
    author = User.objects.create_user(username="author", email="a@example.com", password="Test12345!")
    liker = User.objects.create_user(username="liker", email="l@example.com", password="Test12345!")
    post = Post.objects.create(user=author, description="p", likes=0)

    client.force_login(liker)

    url = reverse("likes:like", kwargs={"post_id": post.post_id})
    resp = client.post(url)

    assert resp.status_code == 302
    assert resp["Location"] == "/"


@pytest.mark.django_db
def test_like_view_calls_service_and_creates_like(client, monkeypatch):
    author = User.objects.create_user(username="author", email="a@example.com", password="Test12345!")
    liker = User.objects.create_user(username="liker", email="l@example.com", password="Test12345!")
    post = Post.objects.create(user=author, description="p", likes=0)

    client.force_login(liker)

    import likes.views as likes_views

    def fake_service(*, user, post):
        PostLike.objects.get_or_create(user=user, post=post)
        return True

    monkeypatch.setattr(likes_views, "like_post_service", fake_service)

    url = reverse("likes:like", kwargs={"post_id": post.post_id})
    resp = client.post(url, data={"next": "/feed/"})

    assert resp.status_code == 302
    assert PostLike.objects.filter(user=liker, post=post).exists()


@pytest.mark.django_db
def test_unlike_view_calls_service_and_deletes_like(client, monkeypatch):
    author = User.objects.create_user(username="author", email="a@example.com", password="Test12345!")
    liker = User.objects.create_user(username="liker", email="l@example.com", password="Test12345!")
    post = Post.objects.create(user=author, description="p", likes=0)

    PostLike.objects.create(user=liker, post=post)

    client.force_login(liker)

    import likes.views as likes_views

    def fake_unlike(*, user, post):
        PostLike.objects.filter(user=user, post=post).delete()
        return True

    monkeypatch.setattr(likes_views, "unlike_post_service", fake_unlike)

    url = reverse("likes:unlike", kwargs={"post_id": post.post_id})
    resp = client.post(url, data={"next": "/feed/"})

    assert resp.status_code == 302
    assert not PostLike.objects.filter(user=liker, post=post).exists()


@pytest.mark.django_db
def test_delete_post_view_requires_login(client):
    author = User.objects.create_user(username="author", email="a@example.com", password="Test12345!")
    post = Post.objects.create(user=author, description="p", likes=0)

    url = reverse("posts:delete", kwargs={"post_id": post.post_id})
    resp = client.post(url)

    assert resp.status_code == 302
    assert "login" in resp["Location"].lower()
