from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import OtpChallenge, OtpFailure


class Command(BaseCommand):
    help = "Purge expired OTP challenges and failures outside security windows."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true")
        parser.add_argument("--days", type=int, default=7)

    @transaction.atomic
    def handle(self, *args, **options):
        days = options["days"]
        if days < 1:
            raise CommandError("Retention must be at least one day.")
        now = timezone.now()
        cutoff = min(
            now - timedelta(days=days),
            now - timedelta(seconds=max(3600, settings.OTP_RESEND_SECONDS)),
        )
        challenges = OtpChallenge.objects.filter(created_at__lt=cutoff, expires_at__lte=now)
        failures = OtpFailure.objects.filter(created_at__lt=cutoff)
        if options["dry_run"]:
            self.stdout.write(
                f"Eligible challenges: {challenges.count()}; failures: {failures.count()}"
            )
        else:
            challenge_count, _ = challenges.delete()
            failure_count, _ = failures.delete()
            self.stdout.write(f"Deleted challenges: {challenge_count}; failures: {failure_count}")
