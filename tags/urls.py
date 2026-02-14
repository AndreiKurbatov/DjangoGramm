from django.urls import path

from tags.views import add_tags_to_post_view

app_name = "tags"

urlpatterns = [
    path("<int:post_id>/tags/add/", add_tags_to_post_view, name="add_tags"),
]
