from typing import Iterable

from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.db import transaction

from posts.models import Post, PostImage
from tags.models import Tag
from tags.services import parse_tags


@transaction.atomic
def create_post(*, author: User, description: str, raw_tags: str, images: Iterable) -> Post:
    post = Post.objects.create(user=author, description=description)

    tag_names = parse_tags(raw_tags)
    if tag_names:
        tags = []
        for name in tag_names:
            t, _ = Tag.objects.get_or_create(name=name)
            tags.append(t)
        post.tags.add(*tags)

    for f in images:
        PostImage.objects.create(post=post, post_image_ref=f)

    return post

@transaction.atomic
def delete_post(*, post_id: int, actor: User) -> None:
    post = Post.objects.select_for_update().get(post_id=post_id)

    if post.user_id != actor.id:
        raise PermissionDenied("You cannot delete this post.")

    for img in post.images.all():
        img.post_image_ref.delete(save=False)

    post.delete()