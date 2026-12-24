from io import BytesIO

from django.conf import settings
from django.core.files.base import ContentFile
from django.db import connection, transaction
from PIL import Image, ImageDraw

from apps.catalog.models import (
    Attribute,
    AttributeValue,
    Category,
    Discount,
    Product,
    ProductImage,
    Specification,
    Variant,
)
from apps.catalog.services import save_variant, set_status
from apps.shipping.models import City, Province, ProvinceRate


@transaction.atomic
def seed():
    if (
        settings.SETTINGS_MODULE != "scripts.demo.settings"
        or connection.settings_dict["NAME"] != "awim_demo"
        or Product.objects.exists()
    ):
        raise RuntimeError("Empty private demo required")
    Category.objects.get_or_create(
        slug="awim-jewelry", defaults={"name": "زیورآلات", "name_en": "Jewelry"}
    )
    province = Province.objects.create(name="تهران")
    City.objects.create(province=province, name="تهران")
    ProvinceRate.objects.create(province=province, fee=35000)
    color = Attribute.objects.create(name="رنگ", name_en="Color")
    options = [
        AttributeValue.objects.create(attribute=color, name=x, name_en=y)
        for x, y in [("آبی", "Blue"), ("سبز", "Green")]
    ]
    material = Attribute.objects.create(name="بسته‌بندی", name_en="Packaging")
    box = AttributeValue.objects.create(attribute=material, name="جعبه", name_en="Box")
    names = {
        "electronics": ("هدفون", "Headphones"),
        "fashion": ("پیراهن", "Shirt"),
        "beauty": ("آینه", "Mirror"),
        "sports": ("قمقمه", "Bottle"),
        "bags": ("کیف", "Bag"),
        "gifts": ("ماگ", "Mug"),
        "home": ("گلدان", "Vase"),
    }
    for i, c in enumerate(Category.objects.filter(parent=None, active=True).order_by("pk")):
        fa, en = names.get(c.slug.removeprefix("awim-"), ("دستبند", "Bracelet"))
        for j in range(2):
            tag = f"{i + 1}0{j}"
            p = Product.objects.create(
                primary_category=c,
                slug="demo-" + tag,
                title=f"{fa} آویم {tag}",
                title_en=f"AWIM {en} {tag}",
                kind="simple" if j else "variable",
                description="نمونهٔ نمایشی آویم",
                description_en="AWIM demonstration sample",
            )
            Specification.objects.create(product=p, value=box)
            if not j:
                p.variation_attributes.add(color)
            for k, values in enumerate([[]] if j else [[options[0]], [options[1]]]):
                save_variant(
                    Variant(product=p, price=250000 + 10000 * k, stock=0 if j and i == 1 else 12),
                    values,
                )
            image = Image.new("RGB", (900, 900), "#f5ecd9")
            draw = ImageDraw.Draw(image)
            draw.rounded_rectangle(
                (120, 120, 780, 780),
                radius=140,
                fill=("#245878", "#167467", "#884431", "#534587")[i % 4],
            )
            draw.text((450, 450), f"{en} {tag}", anchor="mm", font_size=60)
            out = BytesIO()
            image.save(out, "WEBP")
            ProductImage.objects.create(
                product=p,
                cover=True,
                alt=p.title,
                file=ContentFile(out.getvalue(), name=tag + ".webp"),
            )
            set_status(p.pk, "published")
            if i == 0 and j:
                Discount.objects.create(product=p, kind="fixed", value=25000)
    print(Product.objects.count(), "synthetic products")


seed()
