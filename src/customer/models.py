import uuid

from django.conf import settings
from django.db import models

from src.stall.models import MenuList

class Order(models.Model):
    id = models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="orders",
    )
    menu = models.ForeignKey(
        MenuList,
        on_delete=models.CASCADE,
        related_name="orders",
    )
    quantity = models.PositiveIntegerField(default=1)
    status   = models.CharField(max_length=30, default="waiting")
    # date
    date_added  = models.DateTimeField(auto_now_add=True)