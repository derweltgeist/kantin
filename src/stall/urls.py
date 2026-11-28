# src/stall/store/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="store"),
]
