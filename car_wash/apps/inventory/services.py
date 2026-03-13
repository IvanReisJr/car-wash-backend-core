from __future__ import annotations

from uuid import UUID

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import F, Sum

from car_wash.apps.inventory.models import AppointmentMaterial, Product, ServiceRecipe
from car_wash.apps.scheduling.models import Appointment


def create_material_usage_from_recipe(*, appointment_id: UUID) -> list[AppointmentMaterial]:
    with transaction.atomic():
        try:
            appointment = Appointment.objects.select_related("service", "vehicle").get(id=appointment_id)
        except Appointment.DoesNotExist as exc:
            raise ValidationError({"appointment_id": "Appointment not found"}) from exc

        vehicle_size = appointment.vehicle.size_category
        recipes = (
            ServiceRecipe.objects.select_related("product")
            .filter(service_id=appointment.service_id, vehicle_size=vehicle_size)
            .order_by("id")
        )

        created: list[AppointmentMaterial] = []
        for recipe in recipes:
            material, was_created = AppointmentMaterial.objects.get_or_create(
                appointment_id=appointment_id,
                product_id=recipe.product_id,
                defaults={
                    "quantity_used": recipe.suggested_quantity,
                    "unit_cost_at_time": recipe.product.cost_per_unit,
                },
            )
            if was_created:
                created.append(material)
        return created


def confirm_and_deduct_stock(*, appointment_id: UUID) -> None:
    with transaction.atomic():
        try:
            Appointment.objects.only("id").get(id=appointment_id)
        except Appointment.DoesNotExist as exc:
            raise ValidationError({"appointment_id": "Appointment not found"}) from exc

        material_totals = (
            AppointmentMaterial.objects.filter(appointment_id=appointment_id)
            .values("product_id")
            .annotate(total_quantity=Sum("quantity_used"))
            .order_by("product_id")
        )

        for row in material_totals:
            product_id = row["product_id"]
            total_quantity = row["total_quantity"]
            if total_quantity is None:
                continue

            product = Product.objects.select_for_update().get(id=product_id)
            if product.current_stock < total_quantity:
                raise ValidationError({"current_stock": "Insufficient stock"})

            product.current_stock = F("current_stock") - total_quantity
            product.save(update_fields=["current_stock", "updated_at"])
