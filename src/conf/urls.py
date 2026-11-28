# src/home/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("account/signup/", views.signup, name="signup"),
    path("account/login/", views.login_website, name="login"),
    path("account/activate/<uidb64>/<token>/", views.activate, name="activate"),
    path("account/delete/<uidb64>/<token>/", views.delete, name="delete"),
    path("account/delete_confirm", views.confirm_delete, name="confirm_delete"),
    path("account/setup/", views.setup, name="setup"),
    path("account/settings/", views.settings, name="settings")
]