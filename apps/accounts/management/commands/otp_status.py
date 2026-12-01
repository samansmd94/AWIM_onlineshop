from getpass import GetPassWarning, getpass
from ipaddress import ip_address
from warnings import catch_warnings, simplefilter

from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from apps.accounts.mobile import normalize_mobile
from apps.accounts.models import OtpChallenge
from apps.accounts.otp import network_key, request_status


class Command(BaseCommand):
    help = "Report OTP wait times and counts without exposing credentials or identifiers."

    def add_arguments(self, parser):
        parser.add_argument("--remote-address", default="127.0.0.1")

    def handle(self, *args, **options):
        try:
            with catch_warnings():
                simplefilter("error", GetPassWarning)
                mobile = normalize_mobile(getpass("Mobile (hidden): "))
            network = network_key(str(ip_address(options["remote_address"])))
        except (GetPassWarning, EOFError) as exc:
            raise CommandError("Run this command in an interactive terminal.") from exc
        except (ValidationError, ValueError) as exc:
            raise CommandError("Invalid mobile or remote address.") from exc
        now = timezone.now()
        for key, value in request_status(mobile, network, now).items():
            self.stdout.write(f"{key}: {value}")
        latest = (
            OtpChallenge.objects.filter(mobile=mobile)
            .order_by("-created_at")
            .values("closed", "consumed_at", "attempts", "expires_at")
            .first()
        )
        if latest:
            self.stdout.write(
                f"latest_closed: {latest['closed']}, consumed: {bool(latest['consumed_at'])}, "
                f"expired: {latest['expires_at'] <= now}, attempts: {latest['attempts']}"
            )
        else:
            self.stdout.write("No challenge records.")
