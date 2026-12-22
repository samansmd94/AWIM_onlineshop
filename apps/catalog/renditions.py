"""Explicit rendition generation for immutable, uniquely named catalog uploads."""

from hashlib import sha256
from io import BytesIO

from django.core.files.base import ContentFile
from PIL import Image

from .images import optimized_image

WIDTHS = (96, 400, 800)


def path(name, width):
    return f"renditions/v1/{sha256(name.encode()).hexdigest()}/{width}.webp"


def rendition(file, width):
    name = path(file.name, width)
    try:
        if file.storage.exists(name):
            return file.storage.url(name)
    except OSError:
        pass
    return ""


def generate(file):
    storage = file.storage
    missing = [w for w in WIDTHS if not storage.exists(path(file.name, w))]
    if not missing:
        return
    with file.open("rb") as original:
        validated = optimized_image(original)
    with Image.open(validated) as source:
        for width in missing:
            if width >= source.width:
                continue
            height = max(1, round(source.height * width / source.width))
            buf = BytesIO()
            source.resize((width, height), Image.Resampling.LANCZOS).save(buf, "WEBP", quality=85)
            name = path(file.name, width)
            saved = storage.save(name, ContentFile(buf.getvalue()))
            if saved != name:
                # A competing generator won the race. Only discard our own extra copy.
                storage.delete(saved)
