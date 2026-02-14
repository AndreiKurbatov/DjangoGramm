from django.shortcuts import render

from feed.services import get_feed_posts


def feed_view(request):
    posts = get_feed_posts(request.user)
    return render(request, "feed/feed.html", {"posts": posts})
