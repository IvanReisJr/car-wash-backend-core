from __future__ import annotations

import django.db.models.deletion
import django.utils.timezone
from django.db import migrations, models
import uuid


class Migration(migrations.Migration):
    dependencies = [
        ("inventory", "0001_initial"),
    ]

    operations = [
        migrations.RenameField(
            model_name="product",
            old_name="cost_price",
            new_name="unit_cost",
        ),
        migrations.CreateModel(
            name="MaterialUsage",
            fields=[
                ("created_at", models.DateTimeField(default=django.utils.timezone.now)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("quantity_used", models.DecimalField(decimal_places=3, default="0", max_digits=12)),
                ("cost_at_usage", models.DecimalField(decimal_places=2, default="0", max_digits=12)),
                (
                    "appointment",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="material_usages",
                        to="scheduling.appointment",
                    ),
                ),
                (
                    "product",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="material_usages",
                        to="inventory.product",
                    ),
                ),
            ],
        ),
    ]

