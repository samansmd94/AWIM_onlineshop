"""Pillow 13 regression coverage using only synthetic, in-memory images."""

from io import BytesIO

import pytest
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from PIL import Image

from apps.catalog.images import optimized_image
from apps.catalog.management.commands.load_demo_catalog import illustration


def upload(image, format, **kwargs):
    data = BytesIO()
    image.save(data, format, **kwargs)
    return ContentFile(data.getvalue(), name="synthetic." + format.lower())


@pytest.mark.parametrize("format,mode", [("JPEG", "RGB"), ("PNG", "RGBA"), ("WEBP", "RGB")])
def test_supported_formats(format, mode):
    color = (30, 60, 90, 120) if mode == "RGBA" else (30, 60, 90)
    with Image.open(optimized_image(upload(Image.new(mode, (32, 24), color), format))) as result:
        result.load()
        assert result.format == "WEBP"
        assert result.size == (32, 24)
        assert result.mode == mode
        if mode == "RGBA":
            assert result.getpixel((0, 0))[3] == 120


def test_exif_orientation_and_thumbnail(settings):
    settings.CATALOG_IMAGE_OUTPUT_EDGE = 20
    image = Image.new("RGB", (40, 20), "red")
    exif = image.getexif()
    exif[274] = 6
    with Image.open(optimized_image(upload(image, "JPEG", exif=exif))) as result:
        assert result.size == (10, 20)
        assert result.getexif().get(274, 1) == 1


def test_palette_transparency():
    image = Image.new("P", (20, 20), 0)
    image.putpalette([0, 0, 0] + [255, 0, 0] * 255)
    with Image.open(optimized_image(upload(image, "PNG", transparency=0))) as result:
        assert result.mode == "RGBA"
        assert result.getpixel((0, 0))[3] == 0


@pytest.mark.parametrize("mode", ["L", "CMYK"])
def test_color_mode_normalization(mode):
    image = Image.new(mode, (20, 20))
    with Image.open(optimized_image(upload(image, "JPEG"))) as result:
        assert result.mode == "RGB"


def test_corrupt_image_and_animated_webp():
    data = upload(Image.new("RGB", (32, 32)), "PNG").read()
    with pytest.raises(ValidationError):
        optimized_image(ContentFile(data[: len(data) // 2], name="broken.png"))
    animated = upload(
        Image.new("RGB", (32, 32), "red"),
        "WEBP",
        save_all=True,
        append_images=[Image.new("RGB", (32, 32), "blue")],
        duration=50,
    )
    with pytest.raises(ValidationError):
        optimized_image(animated)


def test_dimension_and_bomb_limits(settings, monkeypatch):
    data = upload(Image.new("RGB", (40, 20)), "PNG")
    settings.CATALOG_IMAGE_SOURCE_EDGE = 30
    with pytest.raises(ValidationError):
        optimized_image(data)
    settings.CATALOG_IMAGE_SOURCE_EDGE = 100
    monkeypatch.setattr(Image, "MAX_IMAGE_PIXELS", 300)
    with pytest.raises(ValidationError):
        optimized_image(data)


def test_demo_image_generation():
    with Image.open(illustration(1)) as result:
        result.load()
        assert result.format == "WEBP"
        assert result.size == (480, 360)
