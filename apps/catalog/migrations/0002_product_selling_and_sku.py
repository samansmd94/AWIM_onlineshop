from django.db import migrations, models


def backfill_skus(apps, schema_editor):
    Product = apps.get_model("catalog", "Product")
    Variant = apps.get_model("catalog", "Variant")
    alias = schema_editor.connection.alias
    occupied = set(Variant.objects.using(alias).values_list("sku", flat=True))
    simple_with_sku = set(
        Variant.objects.using(alias).filter(product__kind="simple")
        .exclude(sku="").values_list("product_id", flat=True)
    )
    for product in Product.objects.using(alias).order_by("pk").iterator():
        if product.pk in simple_with_sku:
            continue
        while True:
            with schema_editor.connection.cursor() as cursor:
                cursor.execute("SELECT nextval('catalog_sku_number')")
                code = f"GJ-{cursor.fetchone()[0]:06d}"
            if code not in occupied:
                break
        product.reserved_sku = code
        product.save(using=alias, update_fields=["reserved_sku"])


class Migration(migrations.Migration):
    dependencies = [("catalog", "0001_initial")]

    operations = [
        migrations.AlterModelOptions(
            name="attribute",
            options={"verbose_name": "ویژگی", "verbose_name_plural": "ویژگی‌ها و مقادیر"},
        ),
        migrations.AddField(
            model_name="product", name="reserved_sku",
            field=models.CharField(
                "کد محصول", max_length=64, unique=True, null=True, blank=True, editable=False
            ),
        ),
        migrations.AddField(
            model_name="product", name="selling_enabled",
            field=models.BooleanField("فعال برای فروش", default=True),
        ),
        migrations.RunSQL(
            "CREATE SEQUENCE catalog_sku_number START WITH 101",
            "DROP SEQUENCE catalog_sku_number",
        ),
        migrations.RunPython(backfill_skus, migrations.RunPython.noop),
    ]
