import uuid

from django.db import models
from django.conf import settings

class StallList(models.Model):
    id = models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="stalls",
    )
    stall_desc     = models.CharField(max_length=300, blank=False, default="Put your description here.")
    stall_public   = models.BooleanField(default=False)
    stall_logo     = models.ImageField(
        upload_to="logo/",
        default="logo/default.jpg",
        blank=True,
    )
    stall_banner = models.ImageField(
        upload_to="banner/",
        default="banner/default.jpg",
        blank=True,
    )
    # date
    date_added  = models.DateTimeField(auto_now_add=True)
    date_edited = models.DateTimeField(auto_now=True)
    top_choice  = models.JSONField(blank=False, default=list)

# Create your models here.
class MenuList(models.Model):
    id = models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True)
    user = models.ForeignKey(
        StallList,
        on_delete=models.CASCADE,
        related_name="stalls",
    )
    # title and desc
    menu_title   = models.CharField(max_length=150, blank=False)
    menu_desc    = models.CharField(max_length=300, blank=False)
    menu_photo   = models.ImageField(
        upload_to="menu/",
        default="menu/default.jpg",
        blank=True,
    )
    # date
    date_added  = models.DateTimeField(auto_now_add=True)
    date_edited = models.DateTimeField(auto_now=True)
    # info
    stock = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=20, decimal_places=2)

class MenuGallery(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    menu = models.ForeignKey(
        MenuList,
        on_delete=models.CASCADE,
        related_name="gallery_images",
    )
    image = models.ImageField(upload_to="gallery/")
    caption = models.CharField(max_length=200, blank=True)
    # date
    date_added  = models.DateTimeField(auto_now_add=True)
    date_edited = models.DateTimeField(auto_now=True)

