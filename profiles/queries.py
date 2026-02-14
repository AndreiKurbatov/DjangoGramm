from posts.models import Post
from profiles.models import Profile


def get_profile_by_user(user):
    return Profile.objects.select_related("user").filter(user=user)


def get_posts_by_user(user):
    return (
        Post.objects
        .filter(user=user)
        .prefetch_related("images", "tags")
        .order_by("-post_id")
    )
