from __future__ import annotations

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("inventory", "0003_recipes_and_materials_refactor"),
    ]

    operations = [
        migrations.AlterField(
            model_name="servicerecipe",
            name="product",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="recipes",
                to="inventory.product",
            ),
        ),
        migrations.AlterField(
            model_name="servicerecipe",
            name="service",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="recipes",
                to="scheduling.service",
            ),
        ),
    ]

