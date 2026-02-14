import pytest
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.core.files.uploadedfile import SimpleUploadedFile

from posts.models import Post, PostImage
from tags.models import Tag

from posts.services import create_post, delete_post


@pytest.mark.django_db
def test_create_post_creates_post_with_description_and_author(monkeypatch):
    author = User.objects.create_user(username="author", email="a@example.com", password="Test12345!")

    import posts.services as posts_services
    monkeypatch.setattr(posts_services, "parse_tags", lambda raw: ["django", "coding"])

    img1 = SimpleUploadedFile("img_1.jpg", b"fake-image-bytes-1", content_type="image/jpeg")
    img2 = SimpleUploadedFile("img_2.jpg", b"fake-image-bytes-2", content_type="image/jpeg")

    post = create_post(author=author, description="hello", raw_tags="whatever", images=[img1, img2])

    assert post.description == "hello"
    assert set(post.tags.values_list("name", flat=True)) == {"django", "coding"}

    assert Tag.objects.filter(name="django").exists()
    assert Tag.objects.filter(name="coding").exists()

    assert PostImage.objects.filter(post=post).count() == 2


@pytest.mark.django_db
def test_create_post_with_no_tags_does_not_create_any_tag(monkeypatch):
    author = User.objects.create_user(username="author", email="a@example.com", password="Test12345!")

    import posts.services as posts_services
    monkeypatch.setattr(posts_services, "parse_tags", lambda raw: [])

    post = create_post(author=author, description="no tags", raw_tags="", images=[])

    post.refresh_from_db()
    assert post.tags.count() == 0
    assert Tag.objects.count() == 0
    assert PostImage.objects.filter(post=post).count() == 0


@pytest.mark.django_db
def test_create_post_reuses_existing_tags(monkeypatch):
    author = User.objects.create_user(username="author", email="a@example.com", password="Test12345!")
    Tag.objects.create(name="django")

    import posts.services as posts_services
    monkeypatch.setattr(posts_services, "parse_tags", lambda raw: ["django", "coding"])

    post = create_post(author=author, description="x", raw_tags="x", images=[])

    assert Tag.objects.filter(name="django").count() == 1
    assert set(post.tags.values_list("name", flat=True)) == {"django", "coding"}


@pytest.mark.django_db
def test_delete_post_denies_if_actor_is_not_owner():
    owner = User.objects.create_user(username="owner", email="o@example.com", password="Test12345!")
    other = User.objects.create_user(username="other", email="x@example.com", password="Test12345!")
    post = Post.objects.create(user=owner, description="p", likes=0)

    with pytest.raises(PermissionDenied):
        delete_post(post_id=post.post_id, actor=other)

    assert Post.objects.filter(pk=post.pk).exists()


@pytest.mark.django_db
def test_delete_post_deletes_images_and_post_for_owner(monkeypatch):
    owner = User.objects.create_user(username="owner", email="o@example.com", password="Test12345!")
    post = Post.objects.create(user=owner, description="p", likes=0)

    img1 = PostImage.objects.create(post=post, post_image_ref="posts/1/img_1.jpg")
    PostImage.objects.create(post=post, post_image_ref="posts/1/img_2.jpg")

    called = {"count": 0, "save_flags": []}

    def fake_delete(self, save=True):
        called["count"] += 1
        called["save_flags"].append(save)

    monkeypatch.setattr(type(img1.post_image_ref), "delete", fake_delete, raising=True)

    delete_post(post_id=post.post_id, actor=owner)

    assert not Post.objects.filter(pk=post.pk).exists()

    assert PostImage.objects.filter(post_id=post.post_id).count() == 0

    assert called["count"] == 2
    assert called["save_flags"] == [False, False]