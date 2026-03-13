from __future__ import annotations

from django.db import migrations, models


def map_vehicle_size_values(apps: migrations.state.StateApps, _schema_editor: migrations.SchemaEditor) -> None:
    Vehicle = apps.get_model("fleet", "Vehicle")
    mapping = {
        "small": "P",
        "medium": "M",
        "large": "G",
        "unknown": "M",
        "P": "P",
        "M": "M",
        "G": "G",
        "": "M",
        None: "M",
    }
    for vehicle in Vehicle.objects.all().only("id", "size_category"):
        vehicle.size_category = mapping.get(vehicle.size_category, "M")
        vehicle.save(update_fields=["size_category"])


class Migration(migrations.Migration):
    dependencies = [
        ("fleet", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(map_vehicle_size_values, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="vehicle",
            name="size_category",
            field=models.CharField(
                choices=[("P", "Small"), ("M", "Medium"), ("G", "Large")],
                default="M",
                max_length=1,
            ),
        ),
    ]

