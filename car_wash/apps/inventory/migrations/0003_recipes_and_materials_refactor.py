from __future__ import annotations

from django.db import migrations, models


def populate_product_sku(apps: migrations.state.StateApps, _schema_editor: migrations.SchemaEditor) -> None:
    Product = apps.get_model("inventory", "Product")
    for product in Product.objects.all().only("id", "sku"):
        if product.sku:
            continue
        product.sku = f"SKU-{product.id.hex[:8]}"
        product.save(update_fields=["sku"])


def populate_unit_cost_at_time(apps: migrations.state.StateApps, _schema_editor: migrations.SchemaEditor) -> None:
    AppointmentMaterial = apps.get_model("inventory", "AppointmentMaterial")
    for material in (
        AppointmentMaterial.objects.select_related("product")
        .all()
        .only("id", "unit_cost_at_time", "product__cost_per_unit")
    ):
        if material.unit_cost_at_time and material.unit_cost_at_time != 0:
            continue
        material.unit_cost_at_time = material.product.cost_per_unit
        material.save(update_fields=["unit_cost_at_time"])


class Migration(migrations.Migration):
    dependencies = [
        ("inventory", "0002_product_unit_cost_and_material_usage"),
    ]

    operations = [
        migrations.RenameModel(
            old_name="ServiceMaterial",
            new_name="ServiceRecipe",
        ),
        migrations.RemoveConstraint(
            model_name="servicerecipe",
            name="uniq_service_product_material",
        ),
        migrations.AddConstraint(
            model_name="servicerecipe",
            constraint=models.UniqueConstraint(fields=("service", "product"), name="uniq_service_recipe_product"),
        ),
        migrations.AddField(
            model_name="product",
            name="sku",
            field=models.CharField(blank=True, default="", max_length=64),
        ),
        migrations.RenameField(
            model_name="product",
            old_name="stock_qty",
            new_name="current_stock",
        ),
        migrations.RenameField(
            model_name="product",
            old_name="unit",
            new_name="unit_measure",
        ),
        migrations.RenameField(
            model_name="product",
            old_name="unit_cost",
            new_name="cost_per_unit",
        ),
        migrations.AlterField(
            model_name="product",
            name="unit_measure",
            field=models.CharField(
                choices=[("ml", "mL"), ("g", "g"), ("un", "Unit")],
                default="un",
                max_length=4,
            ),
        ),
        migrations.AlterField(
            model_name="product",
            name="current_stock",
            field=models.DecimalField(decimal_places=2, default="0", max_digits=10),
        ),
        migrations.AlterField(
            model_name="product",
            name="cost_per_unit",
            field=models.DecimalField(decimal_places=2, default="0", max_digits=10),
        ),
        migrations.AlterField(
            model_name="servicerecipe",
            name="standard_quantity",
            field=models.DecimalField(decimal_places=2, default="0", max_digits=10),
        ),
        migrations.RenameField(
            model_name="appointmentmaterial",
            old_name="quantity",
            new_name="quantity_used",
        ),
        migrations.AlterField(
            model_name="appointmentmaterial",
            name="quantity_used",
            field=models.DecimalField(decimal_places=2, default="0", max_digits=10),
        ),
        migrations.AddField(
            model_name="appointmentmaterial",
            name="unit_cost_at_time",
            field=models.DecimalField(decimal_places=2, default="0", max_digits=10),
        ),
        migrations.DeleteModel(
            name="MaterialUsage",
        ),
        migrations.RunPython(populate_product_sku, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="product",
            name="sku",
            field=models.CharField(max_length=64, unique=True),
        ),
        migrations.RunPython(populate_unit_cost_at_time, migrations.RunPython.noop),
    ]

