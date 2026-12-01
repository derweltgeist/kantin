# src/home/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("signup/", views.signup, name="signup"),
    path("login/", views.login_website, name="login"),
    path("activate/<uidb64>/<token>/", views.activate, name="activate"),
    path("delete/<uidb64>/<token>/", views.delete, name="delete"),
    path("delete_confirm/", views.confirm_delete, name="confirm_delete"),
    path("setup/", views.setup, name="setup"),
    path("settings/", views.settings, name="settings")
]