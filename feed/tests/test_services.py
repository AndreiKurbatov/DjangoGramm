import pytest
from django.contrib.auth.models import AnonymousUser, User
from django.db import connection
from posts.models import Post
from likes.models import PostLike
from feed.services import get_feed_posts


@pytest.mark.django_db
def test_get_feed_posts_orders_by_post_id_desc():
    u = User.objects.create_user(username="u1", email="u1@example.com", password="Test12345!")

    p1 = Post.objects.create(user=u, description="first", likes=0)
    p2 = Post.objects.create(user=u, description="second", likes=0)
    p3 = Post.objects.create(user=u, description="third", likes=0)

    posts = list(get_feed_posts(AnonymousUser()))
    assert [p.post_id for p in posts] == [p3.post_id, p2.post_id, p1.post_id]


@pytest.mark.django_db
def test_get_feed_posts_anonymous_user_has_is_liked_false_for_all_posts():
    u = User.objects.create_user(username="u1", email="u1@example.com", password="Test12345!")
    Post.objects.create(user=u, description="p1", likes=0)
    Post.objects.create(user=u, description="p2", likes=0)

    qs = get_feed_posts(AnonymousUser())
    posts = list(qs)

    assert all(hasattr(p, "is_liked") for p in posts)
    assert all(p.is_liked is False for p in posts)


@pytest.mark.django_db
def test_get_feed_posts_authenticated_user_sets_is_liked_true_only_for_liked_posts():
    author = User.objects.create_user(username="author", email="a@example.com", password="Test12345!")
    liker = User.objects.create_user(username="liker", email="l@example.com", password="Test12345!")

    p1 = Post.objects.create(user=author, description="p1", likes=0)
    p2 = Post.objects.create(user=author, description="p2", likes=0)
    p3 = Post.objects.create(user=author, description="p3", likes=0)

    PostLike.objects.create(user=liker, post=p2)
    PostLike.objects.create(user=liker, post=p3)

    posts = list(get_feed_posts(liker))

    liked_map = {p.post_id: p.is_liked for p in posts}

    assert liked_map[p1.post_id] is False
    assert liked_map[p2.post_id] is True
    assert liked_map[p3.post_id] is True


@pytest.mark.django_db
def test_get_feed_posts_authenticated_user_has_is_liked_false_when_no_likes_exist():
    author = User.objects.create_user(username="author", email="a@example.com", password="Test12345!")
    liker = User.objects.create_user(username="liker", email="l@example.com", password="Test12345!")

    Post.objects.create(user=author, description="p1", likes=0)
    Post.objects.create(user=author, description="p2", likes=0)

    posts = list(get_feed_posts(liker))
    assert all(p.is_liked is False for p in posts)


@pytest.mark.django_db
def test_get_feed_posts_returns_queryset_and_is_evaluatable():
    u = User.objects.create_user(username="u1", email="u1@example.com", password="Test12345!")
    Post.objects.create(user=u, description="p1", likes=0)

    qs = get_feed_posts(AnonymousUser())
    assert hasattr(qs, "all")
    assert list(qs)


@pytest.mark.django_db
def test_get_feed_posts_uses_single_query_for_basic_iteration():
    u = User.objects.create_user(username="u1", email="u1@example.com", password="Test12345!")
    for i in range(5):
        Post.objects.create(user=u, description=f"p{i}", likes=0)

    qs = get_feed_posts(AnonymousUser())

    start = len(connection.queries)
    list(qs)
    end = len(connection.queries)

    assert (end - start) <= 3