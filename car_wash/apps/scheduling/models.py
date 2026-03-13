from __future__ import annotations

from django.conf import settings
from django.db import models

from car_wash.apps.authentication.models import BaseModel


class WashBay(BaseModel):
    vendor = models.ForeignKey(
        "vendor.Vendor",
        on_delete=models.PROTECT,
        related_name="wash_bays",
    )
    name = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)


class Service(BaseModel):
    vendor = models.ForeignKey(
        "vendor.Vendor",
        on_delete=models.PROTECT,
        related_name="services",
    )
    wash_bay = models.ForeignKey(
        WashBay,
        on_delete=models.PROTECT,
        related_name="services",
    )
    name = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)


class AppointmentStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    IN_PROGRESS = "in_progress", "In Progress"
    DONE = "done", "Done"
    CANCELLED_FREE = "cancelled_free", "Cancelled Free"
    CANCELLED_PENALTY = "cancelled_penalty", "Cancelled Penalty"


class Appointment(BaseModel):
    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="appointments",
    )
    vehicle = models.ForeignKey(
        "fleet.Vehicle",
        on_delete=models.PROTECT,
        related_name="appointments",
    )
    service = models.ForeignKey(
        Service,
        on_delete=models.PROTECT,
        related_name="appointments",
    )
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    status = models.CharField(
        max_length=32, choices=AppointmentStatus.choices, default=AppointmentStatus.PENDING
    )

    class Meta:
        indexes = [
            models.Index(fields=["service", "start_time"], name="scheduling_appt_svc_start_idx"),
            models.Index(fields=["service", "end_time"], name="scheduling_appt_svc_end_idx"),
            models.Index(fields=["status"], name="scheduling_appt_status_idx"),
        ]
