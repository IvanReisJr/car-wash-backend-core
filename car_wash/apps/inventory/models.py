from __future__ import annotations

from django.db import models

from car_wash.apps.authentication.models import BaseModel
from car_wash.apps.fleet.models import VehicleSize


class UnitMeasure(models.TextChoices):
    ML = "ml", "mL"
    G = "g", "g"
    UN = "un", "Unit"


class Product(BaseModel):
    name = models.CharField(max_length=255)
    sku = models.CharField(max_length=64, unique=True)
    unit_measure = models.CharField(max_length=4, choices=UnitMeasure.choices, default=UnitMeasure.UN)
    current_stock = models.DecimalField(max_digits=10, decimal_places=2, default="0")
    current_stock = models.DecimalField(max_digits=10, decimal_places=3, default="0")
    cost_per_unit = models.DecimalField(max_digits=10, decimal_places=2, default="0")


class ServiceRecipe(BaseModel):
    service = models.ForeignKey(
        "scheduling.Service",
        on_delete=models.PROTECT,
        related_name="recipes",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="recipes",
    )
    vehicle_size = models.CharField(max_length=1, choices=VehicleSize.choices, default=VehicleSize.MEDIUM)
    suggested_quantity = models.DecimalField(max_digits=10, decimal_places=2, default="0")
    suggested_quantity = models.DecimalField(max_digits=10, decimal_places=3, default="0")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["service", "product", "vehicle_size"], name="uniq_service_recipe_product_size"),
        ]


class AppointmentMaterial(BaseModel):
    appointment = models.ForeignKey(
        "scheduling.Appointment",
        on_delete=models.PROTECT,
        related_name="appointment_materials",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="appointment_materials",
    )
    quantity_used = models.DecimalField(max_digits=10, decimal_places=2, default="0")
    quantity_used = models.DecimalField(max_digits=10, decimal_places=3, default="0")
    unit_cost_at_time = models.DecimalField(max_digits=10, decimal_places=2, default="0")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["appointment", "product"], name="uniq_appt_product_material"),
        ]
