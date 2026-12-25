from django.conf import settings
from django.core.files.base import ContentFile
from django.db import connection, transaction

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
        "electronics": ("earbuds", "هدفون", "Earbuds"),
        "fashion": ("shirt", "پیراهن", "Shirt"),
        "beauty": ("cleanser", "پاک‌کننده", "Cleanser"),
        "sports": ("bottle", "قمقمه", "Bottle"),
        "bags": ("trail-pack", "کوله‌پشتی", "Backpack"),
        "gifts": ("mug", "ماگ", "Mug"),
        "home": ("espresso", "اسپرسوساز", "Espresso machine"),
        "jewelry": ("bracelet", "دستبند", "Bracelet"),
    }
    simple = {
        "electronics": ("phone", "گوشی", "Phone"),
        "fashion": ("jeans", "شلوار جین", "Jeans"),
        "beauty": ("sunscreen", "ضد آفتاب", "Sunscreen"),
        "sports": ("exercise-mat", "زیرانداز ورزشی", "Exercise mat"),
        "bags": ("luggage", "چمدان", "Suitcase"),
        "gifts": ("candle", "شمع", "Candle"),
        "home": ("cookware", "سرویس پخت و پز", "Cookware"),
        "jewelry": ("earrings", "گوشواره", "Earrings"),
    }
    for i, c in enumerate(Category.objects.filter(parent=None, active=True).order_by("pk")):
        for j in range(2):
            asset, fa, en = (simple if j else names)[c.slug.removeprefix("awim-")]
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
            photo = (
                settings.BASE_DIR / "static" / "awim" / "storefront" / "curated" / f"{asset}.webp"
            )
            ProductImage.objects.create(
                product=p,
                cover=True,
                alt=p.title,
                file=ContentFile(photo.read_bytes(), name=tag + ".webp"),
            )
            set_status(p.pk, "published")
            if i == 0 and j:
                Discount.objects.create(product=p, kind="fixed", value=25000)
    print(Product.objects.count(), "synthetic products")
