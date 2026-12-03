from io import BytesIO

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from PIL import Image, ImageOps, UnidentifiedImageError


def optimized_image(upload):
    maximum = getattr(settings, "CATALOG_IMAGE_MAX_BYTES", 10 * 1024 * 1024)
    if upload.size > maximum:
        raise ValidationError("حجم تصویر بیش از حد مجاز است.")
    try:
        upload.seek(0)
        with Image.open(upload) as source:
            pixels = getattr(settings, "CATALOG_IMAGE_MAX_PIXELS", 25_000_000)
            if (
                source.format not in {"JPEG", "PNG", "WEBP"}
                or source.width * source.height > pixels
                or max(source.size) > getattr(settings, "CATALOG_IMAGE_SOURCE_EDGE", 10000)
                or getattr(source, "is_animated", False)
            ):
                raise ValidationError("نوع، ابعاد یا تعداد فریم‌های تصویر مجاز نیست.")
            source.verify()
        upload.seek(0)
        with Image.open(upload) as source:
            image = ImageOps.exif_transpose(source)
            mode = "RGBA" if "A" in image.getbands() or "transparency" in image.info else "RGB"
            image = image.convert(mode)
            edge = getattr(settings, "CATALOG_IMAGE_OUTPUT_EDGE", 1600)
            image.thumbnail((edge, edge))
            output = BytesIO()
            image.save(output, "WEBP", quality=86)
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError, SyntaxError) as error:
        raise ValidationError("فایل تصویر سالم و قابل پردازش نیست.") from error
    return ContentFile(output.getvalue(), name="image.webp")
