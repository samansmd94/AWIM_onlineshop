"""Read-only, explicitly illustrative previews for exact legacy demo artwork."""

from functools import lru_cache
from hashlib import sha256

from django.conf import settings
from django.templatetags.static import static

from .templatetags.storefront import category_photo


@lru_cache(maxsize=1)
def legacy_digests():
    path = settings.BASE_DIR / "static/storefront/photos/legacy-demo-sha256.txt"
    return frozenset(path.read_text().splitlines())


def demo_preview(product, image):
    # A demo_key or a storage namespace alone cannot identify staff uploads.
    if (
        not product.demo_key
        or product.demo_key.startswith("awim-real-")
        or not image
        or not image.file.name.startswith("catalog/demo/")
    ):
        return ""
    try:
        with image.file.open("rb") as source:
            data = source.read(65537)
    except OSError:
        return ""
    if len(data) > 65536 or sha256(data).hexdigest() not in legacy_digests():
        return ""
    return static(category_photo(product.primary_category.slug))
