from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
urlpatterns = [
    path('admin/', admin.site.urls),
    path("", include("feed.urls")),
    path("profiles/", include("profiles.urls")),
    path("likes/", include("likes.urls")),
    path("tags/", include("tags.urls")),
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="registration/login.html",
        ),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),

    path("posts/", include("posts.urls")),

    path("registration/", include("registration.urls")),
]
