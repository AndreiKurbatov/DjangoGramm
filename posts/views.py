from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from posts.forms import PostCreateForm
from posts.services import create_post


@login_required
def create_post_view(request):
    if request.method == "POST":
        form = PostCreateForm(request.POST, request.FILES)

        if form.is_valid():
            create_post(
                author=request.user,
                description=form.cleaned_data["description"],
                raw_tags=form.cleaned_data["tags"],
                images=form.cleaned_data["images"],
            )

            messages.success(request, "Post created")
            return redirect("feed:home")
    else:
        form = PostCreateForm()

    return render(request, "posts/create_post.html", {"form": form})