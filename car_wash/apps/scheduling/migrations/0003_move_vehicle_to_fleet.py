from __future__ import annotations

import django.db.models.deletion
from django.db import migrations, models


def copy_vehicles_to_fleet(apps: migrations.state.StateApps, _schema_editor: migrations.SchemaEditor) -> None:
    SchedulingVehicle = apps.get_model("scheduling", "Vehicle")
    FleetVehicle = apps.get_model("fleet", "Vehicle")

    for vehicle in SchedulingVehicle.objects.all():
        FleetVehicle.objects.get_or_create(
            id=vehicle.id,
            defaults={
                "plate": vehicle.plate,
                "brand": vehicle.make,
                "model": vehicle.model,
                "year": None,
                "color": "",
                "size_category": "unknown",
            },
        )


class Migration(migrations.Migration):
    dependencies = [
        ("fleet", "0001_initial"),
        ("scheduling", "0002_rebuild_models"),
    ]

    operations = [
        migrations.RunPython(copy_vehicles_to_fleet, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="appointment",
            name="vehicle",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="appointments",
                to="fleet.vehicle",
            ),
        ),
        migrations.DeleteModel(
            name="Vehicle",
        ),
    ]

