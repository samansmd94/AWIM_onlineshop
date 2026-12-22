"""Public department identities and their existing catalog mappings."""

from dataclasses import dataclass

from django.utils.translation import gettext_lazy

JEWELRY_ROOT = "awim-jewelry"
FORMER_JEWELRY_ROOT = "awim-demo-jewelry"
LEGACY_JEWELRY = ("rings", "necklaces", "bracelets", "earrings", "sets", "anklets", "accessories")
LEGACY_JEWELRY_URLS = (*LEGACY_JEWELRY, FORMER_JEWELRY_ROOT, "Bangle")


@dataclass(frozen=True)
class Department:
    key: str
    name: str
    caption: str
    root_id: int | None = None
    artwork: str = ""
    style: str = "motion"

    @property
    def art(self):
        return (
            f"awim/storefront/covers/{self.key}.webp"
            if self.key in DEPARTMENT_KEYS_BY_SLUG.values()
            else ""
        )

    def roots(self, categories):
        if self.root_id and self.key != "jewelry":
            return [c for c in categories if c.pk == self.root_id]
        slugs = (f"awim-{self.key}", f"awim-demo-{self.key}")
        if self.key == "jewelry":
            slugs = (JEWELRY_ROOT, FORMER_JEWELRY_ROOT, *LEGACY_JEWELRY)
        return [
            category
            for category in categories
            if category.slug in slugs or category.pk == self.root_id
        ]


DEPARTMENTS = (
    Department(
        "electronics", gettext_lazy("Electronics"), gettext_lazy("Technology for every day")
    ),
    Department(
        "fashion", gettext_lazy("Fashion and clothing"), gettext_lazy("Clothing for your style")
    ),
    Department("jewelry", gettext_lazy("Jewelry"), gettext_lazy("Shine in the details")),
    Department("beauty", gettext_lazy("Beauty and health"), gettext_lazy("Daily care")),
    Department("home", gettext_lazy("Home and kitchen"), gettext_lazy("Home tools and essentials")),
    Department("sports", gettext_lazy("Sports and travel"), gettext_lazy("Ready for motion")),
    Department("bags", gettext_lazy("Bags and shoes"), gettext_lazy("For every journey")),
    Department(
        "gifts", gettext_lazy("Gifts and lifestyle"), gettext_lazy("A choice for special moments")
    ),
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


def presentations(request, surface=None):
    from .models import DepartmentPresentation, localized_content

    if not hasattr(request, "_presentations"):
        request._presentations = {
            r.key: r for r in DepartmentPresentation.objects.select_related("root")
        }
    rows = request._presentations
    defaults = DISCOVERY_DEPARTMENTS if surface == "discovery" else DEPARTMENTS
    items = [(i * 10, d) for i, d in enumerate(defaults) if d.key not in rows]
    for r in rows.values():
        if not r.active or not r.root.active or r.root.parent_id:
            continue
        if surface in ("home", "discovery") and not r.homepage:
            continue
        if surface == "navigation" and not r.navigation:
            continue
        url = ""
        if r.artwork:
            try:
                if r.artwork.storage.exists(r.artwork.name):
                    url = r.artwork.url
            except OSError:
                pass
        items.append(
            (
                r.position,
                Department(
                    r.key,
                    localized_content(r, "title"),
                    localized_content(r, "caption"),
                    r.root_id,
                    url,
                    r.style,
                ),
            )
        )
    return [item for _, item in sorted(items, key=lambda pair: (pair[0], pair[1].key))]
