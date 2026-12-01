from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.shipping.models import City, Province


class Command(BaseCommand):
    help = "Create a small set of development-only province and city examples."

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Sample geography requires development settings.")
        sample = {"کردستان": ("سقز", "سنندج"), "تهران": ("تهران", "ری")}
        for name, cities in sample.items():
            province, _ = Province.objects.get_or_create(name=name)
            for city in cities:
                City.objects.get_or_create(province=province, name=city)
        self.stdout.write(self.style.SUCCESS("Development geography is available."))
