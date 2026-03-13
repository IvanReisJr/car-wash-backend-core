from __future__ import annotations

import django.db.models.deletion
import django.utils.timezone
from django.db import migrations, models
import uuid


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("scheduling", "0002_rebuild_models"),
    ]

    operations = [
        migrations.CreateModel(
            name="Product",
            fields=[
                ("created_at", models.DateTimeField(default=django.utils.timezone.now)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("name", models.CharField(max_length=255)),
                ("stock_qty", models.DecimalField(decimal_places=3, default="0", max_digits=12)),
                (
                    "unit",
                    models.CharField(
                        choices=[("unit", "Unit"), ("ml", "mL"), ("l", "L"), ("g", "g"), ("kg", "kg")],
                        default="unit",
                        max_length=16,
                    ),
                ),
                ("cost_price", models.DecimalField(decimal_places=2, default="0", max_digits=12)),
            ],
        ),
        migrations.CreateModel(
            name="AppointmentMaterial",
            fields=[
                ("created_at", models.DateTimeField(default=django.utils.timezone.now)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("quantity", models.DecimalField(decimal_places=3, default="0", max_digits=12)),
                (
                    "appointment",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="appointment_materials",
                        to="scheduling.appointment",
                    ),
                ),
                (
                    "product",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="appointment_materials",
                        to="inventory.product",
                    ),
                ),
            ],
            options={
                "constraints": [
                    models.UniqueConstraint(
                        fields=("appointment", "product"), name="uniq_appt_product_material"
                    )
                ],
            },
        ),
        migrations.CreateModel(
            name="ServiceMaterial",
            fields=[
                ("created_at", models.DateTimeField(default=django.utils.timezone.now)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("standard_quantity", models.DecimalField(decimal_places=3, default="0", max_digits=12)),
                (
                    "product",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="service_materials",
                        to="inventory.product",
                    ),
                ),
                (
                    "service",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="service_materials",
                        to="scheduling.service",
                    ),
                ),
            ],
            options={
                "constraints": [
                    models.UniqueConstraint(fields=("service", "product"), name="uniq_service_product_material")
                ],
            },
        ),
    ]

