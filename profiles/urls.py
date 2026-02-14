from django.urls import path

from profiles.views import profile_detail_view, complete_profile

app_name = "profiles"
urlpatterns = [
    path("complete/", complete_profile, name="complete_profile"),
    path("<str:id>/", profile_detail_view, name="detail"),
]
