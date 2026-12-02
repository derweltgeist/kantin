# src/stall/store/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("menu/", views.menu, name="menu"),
    path("new/", views.new, name="new"),
    path("description/", views.description, name="description"),
]
