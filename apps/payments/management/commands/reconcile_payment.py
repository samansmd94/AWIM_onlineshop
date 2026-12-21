from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError

from apps.cart.services import ShoppingError
from apps.payments.models import PaymentAttempt
from apps.payments.services import verify


class Command(BaseCommand):
    help = "Inspect a payment attempt or explicitly perform authoritative verification."

    def add_arguments(self, parser):
        parser.add_argument("identifier")
        parser.add_argument("--verify", action="store_true")

    def handle(self, *args, **options):
        try:
            attempt = PaymentAttempt.objects.get(identifier=options["identifier"])
        except (PaymentAttempt.DoesNotExist, ValueError, ValidationError):
            raise CommandError("Payment attempt not found") from None
        if options["verify"] and attempt.state in {"requesting", "ready", "unknown"}:
            if not attempt.authority or attempt.provider != "zarinpal":
                raise CommandError("Authority unavailable; investigate with provider support")
            try:
                attempt = verify(attempt)
            except (ShoppingError, ValueError):
                raise CommandError("Payment verification unavailable") from None
        self.stdout.write(
            f"{attempt.identifier}: {attempt.state} ({attempt.provider}/{attempt.environment})"
        )
