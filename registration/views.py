from django.contrib import messages
from django.contrib.auth import login
from django.shortcuts import render, redirect
from django.views.decorators.http import require_http_methods
from .services import activate_profile, activate_user
from registration.forms import SignUpForm


@require_http_methods(["GET", "POST"])
def signup_view(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"]
            password = form.cleaned_data["password"]

            activate_profile(email, password, request)

            messages.success(request, "Check your email to activate your account.")
            return redirect("login")
    else:
        form = SignUpForm()

    return render(request, "registration/signup.html", {"form": form})

@require_http_methods(["GET"])
def activate_view(request, user_id_64, token):
    result = activate_user(user_id_64=user_id_64, token=token)

    if result.ok and result.user:
        login(request, result.user)
        messages.success(request, "Account activated")
        return redirect("profiles:complete_profile")

    messages.error(request, "Activation link is invalid or expired.")
    return redirect("login")