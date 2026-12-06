from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.orders.models import Order
from apps.orders.services import release


class Command(BaseCommand):
    help = "Reconcile expired pending orders"

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **options):
        ids = list(
            Order.objects.filter(
                payment="pending", fulfillment="pending", expires_at__lte=timezone.now()
            ).values_list("pk", flat=True)
        )
        if not options["dry_run"]:
            for pk in ids:
                release(pk, expired=True)
        self.stdout.write(str(len(ids)))
