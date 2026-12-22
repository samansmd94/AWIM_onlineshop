"""Read-only preservation report. Run through manage.py shell."""

import hashlib
import json
from pathlib import Path

from django.apps import apps
from django.conf import settings
from django.core.serializers.json import DjangoJSONEncoder
from django.db import connection, transaction


def fingerprint():
    report = {"format": "gj-preservation-v1", "groups": {}}
    with transaction.atomic():
        with connection.cursor() as cursor:
            cursor.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
        models = [
            *apps.get_app_config("catalog").get_models(),
            *apps.get_app_config("cart").get_models(),
            *apps.get_app_config("wishlist").get_models(),
            *(
                apps.get_model(label)
                for label in (
                    "accounts.User",
                    "accounts.Address",
                    "shipping.Province",
                    "shipping.City",
                )
            ),
        ]
        for model in models:
            rows = list(model.objects.order_by("pk").values())
            report["groups"][model._meta.label] = {
                "count": len(rows),
                "sha256": hashlib.sha256(
                    json.dumps(
                        rows, cls=DjangoJSONEncoder, sort_keys=True, ensure_ascii=False
                    ).encode()
                ).hexdigest(),
            }
        discount = apps.get_model("catalog.Discount")
        through = discount.variants.through
        rows = list(through.objects.order_by("pk").values())
        report["groups"][through._meta.label] = {
            "count": len(rows),
            "sha256": hashlib.sha256(
                json.dumps(rows, cls=DjangoJSONEncoder, sort_keys=True).encode()
            ).hexdigest(),
        }
        media = hashlib.sha256()
        missing = 0
        for image in apps.get_model("catalog.ProductImage").objects.order_by("pk"):
            name = image.file.name
            media.update(json.dumps([image.pk, name]).encode())
            if not name or not image.file.storage.exists(name):
                missing += 1
                continue
            with image.file.storage.open(name, "rb") as stream:
                media.update(hashlib.file_digest(stream, "sha256").digest())
        report["media_sha256"] = media.hexdigest()
        report["missing_media"] = missing
        report["demo_products"] = (
            apps.get_model("catalog.Product")
            .objects.exclude(demo_key__isnull=True)
            .exclude(demo_key="")
            .count()
        )
    return report


def migration_fingerprint(*, exclude_fields=(), exclude_models=()):
    """Hash business tables and the complete local media tree for migration comparison."""
    report = {"format": "awim-migration-preservation-v1", "groups": {}}
    app_labels = (
        "accounts",
        "catalog",
        "cart",
        "wishlist",
        "shipping",
        "orders",
        "payments",
        "reviews",
    )
    with transaction.atomic():
        with connection.cursor() as cursor:
            cursor.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
        for label in app_labels:
            # Include implicit many-to-many tables as well as explicitly declared models.
            for model in apps.get_app_config(label).get_models(include_auto_created=True):
                if model._meta.label in exclude_models:
                    continue
                if model._meta.proxy or not model._meta.managed:
                    continue
                fields = [
                    field.attname
                    for field in model._meta.concrete_fields
                    if field.name not in exclude_fields
                ]
                rows = list(model._base_manager.order_by("pk").values(*fields))
                report["groups"][model._meta.label] = {
                    "count": len(rows),
                    "sha256": hashlib.sha256(
                        json.dumps(
                            rows, cls=DjangoJSONEncoder, sort_keys=True, ensure_ascii=False
                        ).encode()
                    ).hexdigest(),
                }

        root = Path(settings.MEDIA_ROOT)
        if not root.is_dir():
            raise RuntimeError("Configured media directory is unavailable")
        media = hashlib.sha256()
        files = symlinks = 0
        for path in sorted(root.rglob("*")):
            relative = path.relative_to(root).as_posix()
            if path.is_symlink():
                symlinks += 1
                entry = [relative, "symlink", str(path.readlink())]
            elif path.is_file():
                files += 1
                with path.open("rb") as stream:
                    entry = [relative, "file", hashlib.file_digest(stream, "sha256").hexdigest()]
            else:
                continue
            media.update(json.dumps(entry, ensure_ascii=False).encode() + b"\n")
        report["media"] = {"files": files, "symlinks": symlinks, "sha256": media.hexdigest()}
        report["missing_product_media"] = sum(
            not image.file.name or not image.file.storage.exists(image.file.name)
            for image in apps.get_model("catalog.ProductImage").objects.only("file").order_by("pk")
        )
    return report


if __name__ == "__main__":
    print(json.dumps(fingerprint(), sort_keys=True, indent=2))
