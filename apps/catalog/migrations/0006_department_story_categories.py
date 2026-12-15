from django.db import migrations

DEPARTMENTS = (
    (
        "electronics",
        "کالای دیجیتال",
        (
            ("audio", "هدفون و هندزفری"),
            ("mobile", "موبایل و تبلت"),
            ("watch", "ساعت هوشمند"),
            ("computers", "کامپیوتر و لوازم جانبی"),
            ("accessories", "لوازم جانبی دیجیتال"),
        ),
    ),
    (
        "fashion",
        "مد و پوشاک",
        (
            ("casual", "پوشاک روزمره"),
            ("formal", "لباس رسمی"),
            ("accessories", "اکسسوری پوشاک"),
            ("women", "پوشاک زنانه"),
            ("men", "پوشاک مردانه"),
            ("children", "پوشاک کودک"),
        ),
    ),
    (
        "beauty",
        "زیبایی و سلامت",
        (
            ("fragrance", "عطر و ادکلن"),
            ("skincare", "مراقبت پوست"),
            ("makeup", "لوازم آرایشی"),
            ("haircare", "مراقبت مو"),
            ("personal", "بهداشت شخصی"),
        ),
    ),
    (
        "sports",
        "ورزش و سفر",
        (
            ("shoes", "کفش ورزشی"),
            ("fitness", "بدنسازی و تناسب اندام"),
            ("camping", "کمپینگ و سفر"),
            ("equipment", "تجهیزات ورزشی"),
            ("clothes", "پوشاک ورزشی"),
        ),
    ),
    (
        "bags",
        "کیف و کفش",
        (
            ("shoes", "کفش روزمره"),
            ("handbags", "کیف دستی"),
            ("backpacks", "کوله‌پشتی"),
            ("luggage", "کیف سفر"),
        ),
    ),
    (
        "gifts",
        "هدایا و سبک زندگی",
        (
            ("boxes", "پک هدیه"),
            ("occasions", "هدایای مناسبتی"),
            ("stationery", "لوازم تحریر"),
            ("accessories", "اکسسوری شخصی"),
            ("decor", "محصولات دکوراتیو"),
        ),
    ),
)


def add_subcategories(apps, schema_editor):
    categories = apps.get_model("catalog", "Category").objects.using(schema_editor.connection.alias)
    for key, name, children in DEPARTMENTS:
        root, _ = categories.get_or_create(slug=f"awim-{key}", defaults={"name": name})
        for position, (slug, child_name) in enumerate(children):
            categories.get_or_create(
                slug=f"awim-{key}-{slug}",
                defaults={"name": child_name, "parent": root, "position": position},
            )


class Migration(migrations.Migration):
    dependencies = [("catalog", "0005_home_department_categories")]
    operations = [migrations.RunPython(add_subcategories, migrations.RunPython.noop)]
