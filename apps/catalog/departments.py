"""Public department identities and their existing catalog mappings."""

from dataclasses import dataclass

JEWELRY_ROOT = "awim-jewelry"
FORMER_JEWELRY_ROOT = "awim-demo-jewelry"
LEGACY_JEWELRY = ("rings", "necklaces", "bracelets", "earrings", "sets", "anklets", "accessories")
LEGACY_JEWELRY_URLS = (*LEGACY_JEWELRY, FORMER_JEWELRY_ROOT, "Bangle")


@dataclass(frozen=True)
class Department:
    key: str
    name: str
    caption: str

    @property
    def art(self):
        return f"awim/storefront/covers/{self.key}.webp"

    def roots(self, categories):
        slugs = (f"awim-{self.key}", f"awim-demo-{self.key}")
        if self.key == "jewelry":
            slugs = (JEWELRY_ROOT, FORMER_JEWELRY_ROOT, *LEGACY_JEWELRY)
        return [category for category in categories if category.slug in slugs]


DEPARTMENTS = (
    Department("electronics", "کالای دیجیتال", "فناوری برای هر روز"),
    Department("fashion", "مد و پوشاک", "پوشاک برای سبک شما"),
    Department("jewelry", "زیورآلات", "درخشش در جزئیات"),
    Department("beauty", "زیبایی و سلامت", "مراقبت روزانه"),
    Department("home", "خانه و آشپزخانه", "ابزار و لوازم خانه"),
    Department("sports", "ورزش و سفر", "آمادهٔ حرکت"),
    Department("bags", "کیف و کفش", "همراه هر مسیر"),
    Department("gifts", "هدایا و سبک زندگی", "انتخابی برای لحظه‌های خاص"),
)


DISCOVERY_DEPARTMENTS = tuple(DEPARTMENTS[index] for index in (4, 0, 1, 2, 3, 5, 6, 7))


def obsolete_jewelry_ids(categories, *, preserve_former_root=False):
    obsolete = {category.pk for category in categories if category.slug in LEGACY_JEWELRY_URLS}
    roots = {category.pk for category in categories if category.slug == JEWELRY_ROOT}
    if preserve_former_root and not roots:
        roots = {category.pk for category in categories if category.slug == FORMER_JEWELRY_ROOT}
        obsolete.difference_update(roots)
    while True:
        children = {
            category.pk for category in categories if category.parent_id in obsolete | roots
        } - roots
        if children <= obsolete:
            return obsolete
        obsolete.update(children)


def obsolete_jewelry_category(category):
    return not category.hierarchy_active() and category.pk in obsolete_jewelry_ids(
        list(type(category).objects.all())
    )


FORMER_DEPARTMENT_CHILDREN = {
    "electronics": ("audio", "mobile", "watch", "computers", "accessories"),
    "fashion": ("casual", "formal", "accessories", "women", "men", "children"),
    "beauty": ("fragrance", "skincare", "makeup", "haircare", "personal"),
    "home": ("appliances", "cleaning", "kitchenware", "tableware", "decor", "storage"),
    "sports": ("shoes", "fitness", "camping", "equipment", "clothes"),
    "bags": ("shoes", "handbags", "backpacks", "luggage"),
    "gifts": ("boxes", "occasions", "stationery", "accessories", "decor"),
}
DEPARTMENT_KEYS_BY_SLUG = {f"awim-{item.key}": item.key for item in DEPARTMENTS}
LEGACY_DEPARTMENT_KEYS = {
    **{f"awim-demo-{item.key}": item.key for item in DEPARTMENTS},
    **{
        f"awim-{key}-{child}": key
        for key, children in FORMER_DEPARTMENT_CHILDREN.items()
        for child in children
    },
    **dict.fromkeys(LEGACY_JEWELRY_URLS, "jewelry"),
}


def category_url(category):
    from django.urls import reverse

    key = DEPARTMENT_KEYS_BY_SLUG.get(category.slug) or LEGACY_DEPARTMENT_KEYS.get(category.slug)
    if key and (category.slug.startswith("awim-") or not category.active):
        return reverse("catalog:department", args=[key])
    return reverse("catalog:category", args=[category.slug])
