from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseBadRequest
from django.shortcuts import redirect
from django.views.decorators.http import require_POST

from tags.forms import AddTagsForm
from tags.services import add_tags_to_post


@require_POST
@login_required
def add_tags_to_post_view(request, post_id: int):
    form = AddTagsForm(request.POST)
    if not form.is_valid():
        return HttpResponseBadRequest("Invalid tags")

    add_tags_to_post(
        post_id=post_id,
        actor=request.user,
        raw_tags=form.cleaned_data["tags"],
    )

    messages.success(request, "Tags added")
    return redirect("profiles:detail", id=request.user.id)