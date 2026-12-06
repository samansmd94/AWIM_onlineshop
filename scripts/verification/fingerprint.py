"""Read-only preservation report. Run through manage.py shell."""

import hashlib
import json

from django.apps import apps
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


if __name__ == "__main__":
    print(json.dumps(fingerprint(), sort_keys=True, indent=2))
