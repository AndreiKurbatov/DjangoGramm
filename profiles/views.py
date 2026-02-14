from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Sum
from django.shortcuts import render, get_object_or_404, redirect

from profiles.forms import CompleteProfileForm
from profiles.models import Profile
from profiles.queries import get_profile_by_user, get_posts_by_user


def profile_detail_view(request, id):
    user = get_object_or_404(User, id=id)
    profile = get_object_or_404(get_profile_by_user(user))
    posts = get_posts_by_user(user)
    total_likes = posts.aggregate(total=Sum("likes"))["total"] or 0
    return render(request, "profiles/detail.html", {
        "profile": profile,
        "posts": posts,
        "total_likes": total_likes,
        "is_owner_profile": request.user == profile.user
    })

def complete_profile(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        form = CompleteProfileForm(request.POST, request.FILES)
        if form.is_valid():
            request.user.first_name = form.cleaned_data["first_name"]
            request.user.last_name = form.cleaned_data["last_name"]
            request.user.username = form.cleaned_data["username"]
            request.user.save(update_fields=["first_name", "last_name", "username"])

            profile.bio = form.cleaned_data["bio"]

            avatar = form.cleaned_data["avatar"]
            if avatar:
                profile.avatar = avatar

            profile.save()

            messages.success(request, "Profile updated")
            return redirect("profiles:detail", id=request.user.id)
    else:
        form = CompleteProfileForm(initial={
            "first_name": request.user.first_name,
            "last_name": request.user.last_name,
            "username": request.user.username,
            "bio": profile.bio,
        })

    return render(request, "profiles/complete_profile.html", {"form": form})