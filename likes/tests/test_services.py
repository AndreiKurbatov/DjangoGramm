import pytest
from django.contrib.auth.models import User
from posts.models import Post
from likes.models import PostLike
from likes.services import like_post, unlike_post


@pytest.mark.django_db
def test_like_post_returns_false_if_user_is_post_owner():
    owner = User.objects.create_user(username="owner", email="o@example.com", password="Test12345!")
    post = Post.objects.create(user=owner, description="mine", likes=0)

    ok = like_post(user=owner, post=post)

    assert ok is False
    assert PostLike.objects.count() == 0
    post.refresh_from_db()
    assert post.likes == 0


@pytest.mark.django_db
def test_like_post_creates_like_and_increments_counter():
    owner = User.objects.create_user(username="owner", email="o@example.com", password="Test12345!")
    liker = User.objects.create_user(username="liker", email="l@example.com", password="Test12345!")
    post = Post.objects.create(user=owner, description="hello", likes=0)

    ok = like_post(user=liker, post=post)

    assert ok is True
    assert PostLike.objects.filter(user=liker, post=post).exists()

    post.refresh_from_db()
    assert post.likes == 1


@pytest.mark.django_db
def test_like_post_duplicate_like_returns_false_and_does_not_increment_twice():
    owner = User.objects.create_user(username="owner", email="o@example.com", password="Test12345!")
    liker = User.objects.create_user(username="liker", email="l@example.com", password="Test12345!")
    post = Post.objects.create(user=owner, description="hello", likes=0)

    ok1 = like_post(user=liker, post=post)
    ok2 = like_post(user=liker, post=post)

    assert ok1 is True
    assert ok2 is False

    assert PostLike.objects.filter(user=liker, post=post).count() == 1

    post.refresh_from_db()
    assert post.likes == 1


@pytest.mark.django_db
def test_unlike_post_returns_false_when_like_does_not_exist_and_keeps_likes():
    owner = User.objects.create_user(username="owner", email="o@example.com", password="Test12345!")
    liker = User.objects.create_user(username="liker", email="l@example.com", password="Test12345!")
    post = Post.objects.create(user=owner, description="hello", likes=0)

    ok = unlike_post(user=liker, post=post)

    assert ok is False
    assert PostLike.objects.filter(user=liker, post=post).count() == 0
    post.refresh_from_db()
    assert post.likes == 0


@pytest.mark.django_db
def test_unlike_post_deletes_like_and_decrements_counter():
    owner = User.objects.create_user(username="owner", email="o@example.com", password="Test12345!")
    liker = User.objects.create_user(username="liker", email="l@example.com", password="Test12345!")
    post = Post.objects.create(user=owner, description="hello", likes=0)

    assert like_post(user=liker, post=post) is True
    post.refresh_from_db()
    assert post.likes == 1

    ok = unlike_post(user=liker, post=post)

    assert ok is True
    assert PostLike.objects.filter(user=liker, post=post).count() == 0

    post.refresh_from_db()
    assert post.likes == 0


@pytest.mark.django_db
def test_unlike_post_does_not_decrement_below_zero():
    owner = User.objects.create_user(username="owner", email="o@example.com", password="Test12345!")
    liker = User.objects.create_user(username="liker", email="l@example.com", password="Test12345!")
    post = Post.objects.create(user=owner, description="hello", likes=0)

    PostLike.objects.create(user=liker, post=post)

    ok = unlike_post(user=liker, post=post)

    assert ok is True
    post.refresh_from_db()
    assert post.likes == 0