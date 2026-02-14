from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.db import transaction

from posts.models import Post
from tags.models import Tag


def parse_tags(raw: str) -> list[str]:
    if not raw:
        return []
    parts = [p.strip().lower() for p in raw.split(",")]
    out = []
    for p in parts:
        if p and p not in out:
            out.append(p)
    return out

@transaction.atomic
def add_tags_to_post(*, post_id: int, actor: User, raw_tags: str) -> Post:
    post = Post.objects.select_for_update().get(post_id=post_id)

    if post.user_id != actor.id:
        raise PermissionDenied("You cannot edit tags for this post.")

    tag_names = parse_tags(raw_tags)
    if not tag_names:
        return post

    tags = []
    for name in tag_names:
        t, _ = Tag.objects.get_or_create(name=name)
        tags.append(t)

    post.tags.add(*tags)
    return post