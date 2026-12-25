"""Start the isolated Compose demo with a single migration and seed process."""

import os
import secrets
from pathlib import Path

import django
from django.core.management import call_command


def main():
    if os.environ.get("DJANGO_SETTINGS_MODULE") != "scripts.demo.settings":
        raise RuntimeError("Demo settings required")
    if os.environ.get("POSTGRES_HOST") != "showcase-db":
        raise RuntimeError("Showcase database required")
    os.umask(0o077)
    for name in ("DJANGO_SECRET_KEY", "OTP_DIGEST_SECRET"):
        path = Path("/keys") / name
        if not path.exists():
            with path.open("x") as stream:
                stream.write(secrets.token_urlsafe(64))
    django.setup()
    from apps.catalog.models import Product

    call_command("migrate", interactive=False)
    if not Product.objects.exists() and not Path("/keys/seeded").exists():
        from scripts.demo.seed import seed

        seed()
        Path("/keys/seeded").touch()
    print("AWIMShop demo http://127.0.0.1:8766/ — keep this OTP terminal private")
    call_command("runserver", "0.0.0.0:8766", use_reloader=False)


if __name__ == "__main__":
    main()
