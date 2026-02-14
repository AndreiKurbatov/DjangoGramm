from django.db.models import OuterRef, Exists, Value, BooleanField

from likes.models import PostLike
from posts.models import Post


def get_feed_posts(user):
    queryset = (
        Post.objects
        .select_related("user", "user__profile")
        .prefetch_related("images", "tags")
        .order_by("-post_id")
    )

    if user.is_authenticated:
        liked_q = PostLike.objects.filter(
            user=user,
            post_id=OuterRef("pk")
        )
        queryset = queryset.annotate(is_liked=Exists(liked_q))
    else:
        queryset = queryset.annotate(
            is_liked=Value(False, output_field=BooleanField())
        )

    return queryset
