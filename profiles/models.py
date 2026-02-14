from django.contrib.auth.models import User
from django.db import models

from django_gramm.storages import AvatarsStorage


def avatar_upload_path(instance, filename):
    return f"avatars/{instance.user.id}/{filename}"

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(blank=True)
    avatar = models.ImageField(
        storage=AvatarsStorage(),
        upload_to=avatar_upload_path
    )

    class Meta:
        db_table = "profiles"

    def __str__(self):
        return f"Profile(user={self.user.username})"