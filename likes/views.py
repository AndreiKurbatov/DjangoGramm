from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST
from likes.services import like_post as like_post_service, unlike_post as unlike_post_service
from posts.models import Post
from posts.services import delete_post


@login_required
@require_POST
def like_post(request, post_id: int):
    post = get_object_or_404(Post, pk=post_id)
    like_post_service(user=request.user, post=post)
    next_url = request.POST.get("next") or request.META.get("HTTP_REFERER") or "/"
    return redirect(next_url)

@login_required
@require_POST
def unlike_post(request, post_id: int):
    post = get_object_or_404(Post, pk=post_id)
    unlike_post_service(user=request.user, post=post)
    next_url = request.POST.get("next") or request.META.get("HTTP_REFERER") or "/"
    return redirect(next_url)

@require_POST
@login_required
def delete_post_view(request, post_id: int):
    delete_post(post_id=post_id, actor=request.user)
    messages.success(request, "Post deleted")
    return redirect("profiles:detail", id=request.user.id)