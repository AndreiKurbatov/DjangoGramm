from django.urls import path

from likes.views import like_post, unlike_post

app_name = "likes"
urlpatterns = [
    path("like/<int:post_id>/", like_post, name="like"),
    path("unlike/<int:post_id>/", unlike_post, name="unlike"),
]
