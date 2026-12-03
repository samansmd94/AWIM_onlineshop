from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("catalog", "0003_attribute_menu_label")]
    operations = [
        migrations.CreateModel(
            name="RetiredSKU",
            fields=[
                (
                    "code",
                    models.CharField(
                        max_length=64,
                        primary_key=True,
                        serialize=False,
                        verbose_name="شناسهٔ بازنشسته",
                    ),
                )
            ],
            options={"verbose_name": "شناسهٔ بازنشسته", "verbose_name_plural": "شناسه‌های بازنشسته"},
        ),
    ]
