from django.contrib.auth.models import User
from django.db import models

from posts.models import Post


class PostLike(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="post_likes")
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="like_entries")

    class Meta:
        db_table = "posts_likes"
        constraints = [
            models.UniqueConstraint(fields=["user", "post"], name="uq_post_like_user_post")
        ]