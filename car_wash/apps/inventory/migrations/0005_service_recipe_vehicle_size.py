from __future__ import annotations

from django.db import migrations, models


def populate_recipe_vehicle_size(apps: migrations.state.StateApps, _schema_editor: migrations.SchemaEditor) -> None:
    ServiceRecipe = apps.get_model("inventory", "ServiceRecipe")
    for recipe in ServiceRecipe.objects.all().only("id", "vehicle_size"):
        if recipe.vehicle_size:
            continue
        recipe.vehicle_size = "M"
        recipe.save(update_fields=["vehicle_size"])


class Migration(migrations.Migration):
    dependencies = [
        ("inventory", "0004_alter_servicerecipe_fields"),
    ]

    operations = [
        migrations.AddField(
            model_name="servicerecipe",
            name="vehicle_size",
            field=models.CharField(
                choices=[("P", "Small"), ("M", "Medium"), ("G", "Large")],
                default="M",
                max_length=1,
            ),
        ),
        migrations.RenameField(
            model_name="servicerecipe",
            old_name="standard_quantity",
            new_name="suggested_quantity",
        ),
        migrations.RemoveConstraint(
            model_name="servicerecipe",
            name="uniq_service_recipe_product",
        ),
        migrations.RunPython(populate_recipe_vehicle_size, migrations.RunPython.noop),
        migrations.AddConstraint(
            model_name="servicerecipe",
            constraint=models.UniqueConstraint(
                fields=("service", "product", "vehicle_size"),
                name="uniq_service_recipe_product_size",
            ),
        ),
    ]

