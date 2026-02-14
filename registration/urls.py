from django.urls import path

from registration.views import signup_view, activate_view

app_name = "registration"

urlpatterns = [
    path("signup/", signup_view, name="signup"),
    path("activate/<str:user_id_64>/<str:token>/", activate_view, name="activate"),
]