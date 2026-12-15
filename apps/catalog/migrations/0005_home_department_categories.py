from django.db import migrations

HOME_SUBCATEGORIES = (
    ("home-appliances", "لوازم برقی خانگی"),
    ("home-cleaning", "نظافت و شست‌وشو"),
    ("home-kitchenware", "لوازم آشپزخانه"),
    ("home-tableware", "ظروف و پذیرایی"),
    ("home-decor", "دکوراسیون منزل"),
    ("home-storage", "نظم‌دهنده‌ها"),
)


def add_home_categories(apps, schema_editor):
    categories = apps.get_model("catalog", "Category").objects.using(schema_editor.connection.alias)
    parent, _ = categories.get_or_create(slug="awim-home", defaults={"name": "خانه و آشپزخانه"})
    for position, (slug, name) in enumerate(HOME_SUBCATEGORIES):
        categories.get_or_create(
            slug=f"awim-{slug}",
            defaults={"name": name, "parent": parent, "position": position},
        )


class Migration(migrations.Migration):
    dependencies = [("catalog", "0004_retiredsku")]
    operations = [migrations.RunPython(add_home_categories, migrations.RunPython.noop)]
