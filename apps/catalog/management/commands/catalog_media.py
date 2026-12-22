from django.core.exceptions import ValidationError
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand, CommandError

from apps.catalog.models import DepartmentPresentation, ProductImage
from apps.catalog.renditions import WIDTHS, generate, path


def inventory(prefix=""):
    dirs, files = default_storage.listdir(prefix)
    for name in sorted(files):
        yield prefix + name
    for folder in sorted(dirs):
        yield from inventory(prefix + folder + "/")


class Command(BaseCommand):
    help = "Read-only media inventory by default. Uncertain ownership never implies safe deletion."

    def add_arguments(self, parser):
        parser.add_argument(
            "--generate", action="store_true", help="Build missing product renditions"
        )

    def handle(self, *args, **options):
        references = set(
            DepartmentPresentation.objects.exclude(artwork="").values_list("artwork", flat=True)
        )
        derived = set()
        failures = 0
        for image in ProductImage.objects.exclude(file="").iterator():
            references.add(image.file.name)
            derived.update(path(image.file.name, w) for w in WIDTHS)
            if options["generate"]:
                try:
                    generate(image.file)
                except (OSError, ValidationError):
                    failures += 1
                    self.stderr.write(f"Failed image {image.pk}")
        for name in inventory():
            if name in references:
                label = "referenced"
            elif name in derived:
                label = "rendition"
            else:
                label = "uncertain"
            self.stdout.write(f"{label} {name!r}")
        if failures:
            raise CommandError(f"{failures} failed images")
