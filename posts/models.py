from django.contrib.auth.models import User
from django.db import models

from django_gramm.storages import PostImagesStorage
from tags.models import Tag


class Post(models.Model):
    post_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="posts",
    )
    description = models.TextField(blank=True)
    likes = models.PositiveIntegerField(default=0)
    tags = models.ManyToManyField(Tag, related_name="posts")

    class Meta:
        db_table = "posts"

    def __str__(self) -> str:
        return f"Post({self.post_id}) by user_id={self.user_id}"


def post_upload_path(instance, filename):
    return f"posts/{instance.post.post_id}/{filename}"


class PostImage(models.Model):
    post_image_id = models.AutoField(primary_key=True)
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="images",
    )
    post_image_ref = models.ImageField(
        storage=PostImagesStorage(),
        upload_to=post_upload_path
    )

    class Meta:
        db_table = "post_images"

    def __str__(self) -> str:
        return f"PostImage({self.post_image_id}) for post_id={self.post_id}"
