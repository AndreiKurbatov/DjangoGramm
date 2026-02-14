import pytest
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied

from posts.models import Post
from tags.models import Tag
from tags.services import parse_tags, add_tags_to_post

def test_parse_tags_empty_returns_empty_list():
    assert parse_tags("") == []
    assert parse_tags(None) == []


def test_parse_tags_strips_lowercases_and_splits():
    assert parse_tags(" Django , Coding ,  Python ") == ["django", "coding", "python"]


def test_parse_tags_removes_duplicates_preserves_first_occurrence_order():
    assert parse_tags("Django, django, DJANGO, coding, Coding") == ["django", "coding"]


def test_parse_tags_ignores_empty_parts():
    assert parse_tags("django, , , coding,  ,") == ["django", "coding"]

@pytest.mark.django_db
def test_add_tags_to_post_raises_permission_denied_if_actor_is_not_owner():
    owner = User.objects.create_user(username="owner", email="o@example.com", password="Test12345!")
    other = User.objects.create_user(username="other", email="x@example.com", password="Test12345!")

    post = Post.objects.create(user=owner, description="post")

    with pytest.raises(PermissionDenied) as e:
        add_tags_to_post(post_id=post.post_id, actor=other, raw_tags="django, coding")

    assert "You cannot edit tags" in str(e.value)


@pytest.mark.django_db
def test_add_tags_to_post_returns_post_and_does_nothing_when_no_tags():
    owner = User.objects.create_user(username="owner", email="o@example.com", password="Test12345!")
    post = Post.objects.create(user=owner, description="post")

    res = add_tags_to_post(post_id=post.post_id, actor=owner, raw_tags="   ,  , ")

    assert res.post_id == post.post_id
    assert post.tags.count() == 0


@pytest.mark.django_db
def test_add_tags_to_post_creates_missing_tags_and_links_them():
    owner = User.objects.create_user(username="owner", email="o@example.com", password="Test12345!")
    post = Post.objects.create(user=owner, description="post")

    res = add_tags_to_post(post_id=post.post_id, actor=owner, raw_tags="django, coding")

    assert res.post_id == post.post_id

    assert Tag.objects.filter(name="django").exists()
    assert Tag.objects.filter(name="coding").exists()

    names = list(post.tags.order_by("name").values_list("name", flat=True))
    assert names == ["coding", "django"]


@pytest.mark.django_db
def test_add_tags_to_post_does_not_duplicate_existing_tag_relations():
    owner = User.objects.create_user(username="owner", email="o@example.com", password="Test12345!")
    post = Post.objects.create(user=owner, description="post")

    add_tags_to_post(post_id=post.post_id, actor=owner, raw_tags="django, coding")
    assert post.tags.count() == 2
    assert Tag.objects.count() == 2

    add_tags_to_post(post_id=post.post_id, actor=owner, raw_tags="Django, django, CODING")

    assert Tag.objects.count() == 2
    assert post.tags.count() == 2


@pytest.mark.django_db
def test_add_tags_to_post_appends_new_tags_without_removing_old_ones():
    owner = User.objects.create_user(username="owner", email="o@example.com", password="Test12345!")
    post = Post.objects.create(user=owner, description="post")

    add_tags_to_post(post_id=post.post_id, actor=owner, raw_tags="django")
    add_tags_to_post(post_id=post.post_id, actor=owner, raw_tags="coding, python")

    names = set(post.tags.values_list("name", flat=True))
    assert names == {"django", "coding", "python"}