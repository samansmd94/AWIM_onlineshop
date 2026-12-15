"""Validate the exact-model catalog input before any database or storage writes."""

import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

from django.contrib.staticfiles.finders import find
from django.core.management.base import CommandError
from django.core.validators import validate_slug
from PIL import Image

from .departments import DEPARTMENTS

DEPARTMENT_COUNTS = {department.key: 5 for department in DEPARTMENTS}


def require(condition, message):
    if not condition:
        raise CommandError(message)


def evidence_url(value):
    if not isinstance(value, str):
        return False
    try:
        parsed = urlsplit(value)
        return parsed.scheme == "https" and bool(parsed.hostname)
    except ValueError:
        return False


def load_replacement(manifest, *, development_preview=False, flat_market=False):
    try:
        path = Path(manifest).resolve(strict=True)
        document = json.loads(path.read_text(encoding="utf-8"))
        entries = document["products"]
        require(
            development_preview == (document.get("development_preview") is True),
            "Use the development-preview mode only with an explicitly marked preview manifest.",
        )
    except (OSError, ValueError, TypeError, KeyError) as error:
        raise CommandError(f"Unable to read replacement manifest: {error}") from error
    require(
        isinstance(entries, list) and all(isinstance(row, dict) for row in entries),
        "Replacement products must be a list of objects.",
    )
    require(
        len(entries) == 40
        and all(isinstance(row.get("department"), str) for row in entries)
        and Counter(row.get("department") for row in entries) == DEPARTMENT_COUNTS,
        "Replacement requires forty researched products, five per department.",
    )
    identities = set()
    slugs = set()
    files = set()
    for row in entries:
        slug = row.get("slug", "")
        for field in (
            "slug",
            "title",
            "brand_or_supplier",
            "model",
            "category",
            "summary",
            "description",
            "availability",
        ):
            require(
                isinstance(row.get(field), str) and row[field].strip(), f"{slug}: missing {field}."
            )
        validate_slug(slug)
        require(
            len(f"awim-preview-{slug}" if development_preview else f"awim-real-{slug}") <= 40
            and slug not in slugs,
            f"{slug}: duplicate or oversized identity.",
        )
        slugs.add(slug)
        identity = (row["brand_or_supplier"].strip().casefold(), row["model"].strip().casefold())
        require(identity not in identities, f"{slug}: duplicate exact product identity.")
        identities.add(identity)
        require(
            evidence_url(row.get("iranian_product_url")),
            f"{slug}: missing Iranian product evidence.",
        )
        if flat_market:
            require(
                row["category"] == f"awim-{row['department']}", f"{slug}: expected main category."
            )
            demand = row.get("market_demand")
            require(
                isinstance(demand, dict)
                and demand.get("kind")
                in {"sales", "ranking", "buyer_feedback", "retailer_breadth", "listing_only"}
                and evidence_url(demand.get("url"))
                and isinstance(demand.get("observation"), str)
                and demand["observation"].strip()
                and isinstance(demand.get("limitations"), str)
                and demand["limitations"].strip(),
                f"{slug}: document the market evidence and its limitations.",
            )
            try:
                date = datetime.fromisoformat(demand["observed_at"])
                require(date.utcoffset() is not None, f"{slug}: demand timestamp needs a timezone.")
            except (KeyError, TypeError, ValueError) as error:
                raise CommandError(f"{slug}: invalid demand timestamp.") from error
        specs = row.get("specifications")
        require(
            isinstance(specs, dict)
            and specs
            and all(
                isinstance(value, str) and str(key).strip() and value.strip()
                for key, value in specs.items()
            ),
            f"{slug}: missing verified specifications.",
        )
        price = row.get("iranian_price")
        if price is not None or not development_preview:
            require(isinstance(price, dict), f"{slug}: missing Iranian price evidence.")
            require(
                evidence_url(price.get("url"))
                and isinstance(price.get("retailer"), str)
                and price["retailer"].strip()
                and type(price.get("observed")) is int
                and price["observed"] > 0
                and price.get("unit") in {"IRR", "IRT"}
                and type(price.get("toman")) is int
                and price["toman"] > 0
                and price["toman"] != 100000
                and price["observed"] == price["toman"] * (10 if price["unit"] == "IRR" else 1),
                f"{slug}: invalid Iranian price evidence, conversion or placeholder.",
            )
            try:
                observed = datetime.fromisoformat(price["observed_at"])
                require(
                    observed.utcoffset() is not None, f"{slug}: price timestamp needs a timezone."
                )
            except (KeyError, TypeError, ValueError) as error:
                raise CommandError(f"{slug}: invalid price timestamp.") from error
        gallery = row.get("gallery")
        require(isinstance(gallery, list) and gallery, f"{slug}: missing primary media.")
        require(
            development_preview or len(gallery) >= 3 or row.get("gallery_limitation"),
            f"{slug}: document the gallery limitation.",
        )
        for image in gallery:
            require(isinstance(image, dict), f"{slug}: invalid media declaration.")
            illustrative = image.get("kind") == "illustration"
            if illustrative:
                require(
                    development_preview
                    and len(gallery) == 1
                    and image.get("origin") == "awim_generated_development_illustration"
                    and isinstance(image.get("alt"), str)
                    and image["alt"].startswith("تصویر نمایشی")
                    and image.get("static_file") == f"awim/storefront/development/{slug}.webp",
                    f"{slug}: invalid development illustration.",
                )
                asset = find(image["static_file"])
                require(asset is not None, f"{slug}: development illustration is missing.")
                local = Path(asset).resolve()
            else:
                require(
                    image.get("genuine_exact_product") is True
                    and image.get("approved_for_storefront") is True
                    and evidence_url(image.get("source_url"))
                    and all(
                        isinstance(image.get(field), str) and image[field].strip()
                        for field in ("rights", "permission_evidence", "file", "alt")
                    ),
                    f"{slug}: incomplete exact-product photograph or reuse evidence.",
                )
                local = (path.parent / image["file"]).resolve()
                require(local.is_relative_to(path.parent), f"{slug}: invalid gallery path.")
            require(
                local not in files and local.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"},
                f"{slug}: invalid gallery path.",
            )
            files.add(local)
            try:
                with Image.open(local, formats=("WEBP", "JPEG", "PNG")) as source:
                    source.verify()
            except (OSError, ValueError, Image.DecompressionBombError) as error:
                raise CommandError(f"{slug}: unreadable photograph {image['file']}.") from error
            image["local_path"] = local
    return entries
