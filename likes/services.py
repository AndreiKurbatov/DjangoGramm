from django.contrib.auth.models import User
from django.db import transaction, IntegrityError

from django.db.models import F

from likes.models import PostLike
from posts.models import Post


def like_post(*, user: User, post: Post) -> bool:
    if post.user_id == user.id:
        return False

    try:
        with transaction.atomic():
            PostLike.objects.create(user=user, post=post)
            Post.objects.filter(pk=post.pk).update(likes=F("likes") + 1)
        return True
    except IntegrityError:
        return False

def unlike_post(*, user: User, post: Post) -> bool:
    with transaction.atomic():
        deleted, _ = PostLike.objects.filter(user=user, post=post).delete()
        if deleted:
            Post.objects.filter(pk=post.pk, likes__gt=0).update(likes=F("likes") - 1)
            return True
    return False
