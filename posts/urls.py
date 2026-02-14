from django.urls import path

from likes.views import delete_post_view
from posts.views import create_post_view

app_name = "posts"

urlpatterns = [
    path("new/", create_post_view, name="create_post"),
    path("<int:post_id>/delete/", delete_post_view, name="delete"),
]