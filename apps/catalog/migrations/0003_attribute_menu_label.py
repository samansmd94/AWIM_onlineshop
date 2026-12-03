from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("catalog", "0002_product_selling_and_sku")]
    operations = [
        migrations.AlterModelOptions(
            name="category", options={"ordering": ["position", "pk"], "verbose_name": "دسته",
                                      "verbose_name_plural": "دسته‌بندی‌ها"},
        ),
        migrations.AlterModelOptions(
            name="attribute",
            options={"verbose_name": "ویژگی", "verbose_name_plural": "ویژگی‌ها"},
        ),
    ]
