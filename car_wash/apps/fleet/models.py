from __future__ import annotations

from django.conf import settings
from django.db import models

from car_wash.apps.authentication.models import BaseModel


class SizeCategory(models.TextChoices):
    UNKNOWN = "unknown", "Unknown"
    SMALL = "small", "Small"
    MEDIUM = "medium", "Medium"
    LARGE = "large", "Large"


class VehicleSize(models.TextChoices):
    SMALL = "P", "Small"
    MEDIUM = "M", "Medium"
    LARGE = "G", "Large"


class Vehicle(BaseModel):
    plate = models.CharField(max_length=16, unique=True)
    brand = models.CharField(max_length=64, blank=True, default="")
    model = models.CharField(max_length=64, blank=True, default="")
    year = models.PositiveSmallIntegerField(null=True, blank=True)
    color = models.CharField(max_length=32, blank=True, default="")
    size_category = models.CharField(
        max_length=1, choices=VehicleSize.choices, default=VehicleSize.MEDIUM
    )


class Driver(BaseModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="driver_profile",
    )
    phone = models.CharField(max_length=32, blank=True, default="")
    preferences = models.JSONField(blank=True, default=dict)
