import secrets
import uuid
from datetime import timedelta
from enum import Enum
from ipaddress import ip_address
from math import ceil

from django.conf import settings
from django.db import DatabaseError, transaction
from django.utils import timezone
from django.utils.crypto import constant_time_compare, salted_hmac
from django.views.decorators.debug import sensitive_variables

from apps.notifications import sms
from config.operations import logger

from .models import OtpChallenge, OtpFailure, OtpScope, User


class VerificationStatus(Enum):
    INVALID = "invalid"
    EXPIRED = "expired"
    CLOSED = "closed"
    LIMITED = "limited"


class SendLimited(Exception):
    def __init__(self, *, retry_after, cooldown_only):
        self.retry_after = retry_after
        self.cooldown_only = cooldown_only
        super().__init__("OTP request temporarily restricted")


def window_status(queryset, limit, now):
    count = queryset.count()
    if count < limit:
        return count, 0
    boundary = queryset.order_by("-created_at").values_list("created_at", flat=True)[limit - 1]
    return count, ceil((boundary + timedelta(hours=1) - now).total_seconds())


def request_status(mobile, network, now):
    cutoff = now - timedelta(hours=1)
    window = OtpChallenge.objects.filter(created_at__gt=cutoff)
    mobile_window = window.filter(mobile=mobile)
    failures = OtpFailure.objects.filter(mobile=mobile, created_at__gt=cutoff)
    mobile_count, mobile_wait = window_status(mobile_window, settings.OTP_MOBILE_SEND_LIMIT, now)
    network_count, network_wait = window_status(
        window.filter(network_key=network), settings.OTP_NETWORK_SEND_LIMIT, now
    )
    failure_count, failure_wait = window_status(failures, settings.OTP_MOBILE_FAILURE_LIMIT, now)
    cooldown = timedelta(seconds=settings.OTP_RESEND_SECONDS)
    latest = (
        OtpChallenge.objects.filter(
            mobile=mobile, consumed_at__isnull=True, created_at__gt=now - cooldown
        )
        .order_by("-created_at")
        .values_list("created_at", flat=True)
        .first()
    )
    return {
        "mobile_requests": mobile_count,
        "network_requests": network_count,
        "verification_failures": failure_count,
        "mobile_wait_seconds": mobile_wait,
        "network_wait_seconds": network_wait,
        "failure_wait_seconds": failure_wait,
        "cooldown_seconds": ceil((latest + cooldown - now).total_seconds()) if latest else 0,
    }


def network_key(remote_address):
    try:
        address = ip_address(remote_address)
        address = getattr(address, "ipv4_mapped", None) or address
    except ValueError:
        address = "unknown"
    return salted_hmac("accounts.otp.network", str(address), algorithm="sha256").hexdigest()


def request_network_key(request):
    remote = request.META.get("REMOTE_ADDR")
    # Gunicorn leaves REMOTE_ADDR empty for the private Unix socket. Nginx
    # overwrites X-Forwarded-For with a single client address on that link.
    if settings.OTP_TRUST_UNIX_PROXY and remote == "":
        remote = request.META.get("HTTP_X_FORWARDED_FOR", "")
    return network_key(remote)


@sensitive_variables()
def code_digest(challenge_id, code):
    return salted_hmac(
        "accounts.otp.code",
        f"{challenge_id}:{code}",
        secret=settings.OTP_DIGEST_SECRET,
        algorithm="sha256",
    ).hexdigest()


def lock_scope(key):
    OtpScope.objects.select_for_update().get_or_create(key=key)


@sensitive_variables()
def issue(mobile, network, previous_id=None):
    sms.ensure_available()
    with transaction.atomic():
        lock_scope(f"mobile:{mobile}")
        lock_scope(f"network:{network}")
        now = timezone.now()
        status = request_status(mobile, network, now)
        restriction = max(
            status["mobile_wait_seconds"],
            status["network_wait_seconds"],
            status["failure_wait_seconds"],
        )
        retry_after = max(restriction, status["cooldown_seconds"])
        if retry_after:
            raise SendLimited(retry_after=retry_after, cooldown_only=not restriction)
        challenge_id = uuid.uuid4()
        code = f"{secrets.randbelow(100000):05d}"
        if previous_id:
            OtpChallenge.objects.filter(pk=previous_id, mobile=mobile).update(closed=True)
        challenge = OtpChallenge.objects.create(
            id=challenge_id,
            mobile=mobile,
            network_key=network,
            digest=code_digest(challenge_id, code),
            created_at=now,
            expires_at=now + timedelta(seconds=settings.OTP_TTL_SECONDS),
        )
    failure = None
    try:
        sms.send_otp(mobile, code)
    except sms.SmsUnavailable as exc:
        failure = exc.category
    except OSError:
        failure = sms.DeliveryFailure.AMBIGUOUS
    # Provider I/O is outside the issuance transaction. Recheck the challenge
    # under the mobile lock before binding it to the caller's session.
    try:
        with transaction.atomic():
            lock_scope(f"mobile:{mobile}")
            challenge.refresh_from_db()
            newer = OtpChallenge.objects.filter(
                mobile=mobile, created_at__gt=challenge.created_at
            ).exists()
            if failure or newer or challenge.closed or challenge.expires_at <= timezone.now():
                challenge.closed = True
                challenge.save(update_fields=["closed"])
                failure = failure or sms.DeliveryFailure.AMBIGUOUS
    except (DatabaseError, OtpChallenge.DoesNotExist):
        # The committed, rate-counted challenge remains unbound and expires.
        failure = sms.DeliveryFailure.AMBIGUOUS
    if failure:
        logger.warning("otp delivery unavailable")
        raise sms.SmsUnavailable(failure)
    return challenge


@sensitive_variables()
@transaction.atomic
def verify(challenge_id, mobile, code, *, detailed=False):
    lock_scope(f"mobile:{mobile}")
    challenge = OtpChallenge.objects.filter(pk=challenge_id, mobile=mobile).first()
    now = timezone.now()

    def reject(status):
        return status if detailed else None

    if challenge is None or challenge.closed or challenge.consumed_at is not None:
        return reject(VerificationStatus.CLOSED)
    if challenge.expires_at <= now:
        return reject(VerificationStatus.EXPIRED)
    if (
        challenge.attempts >= settings.OTP_CHALLENGE_ATTEMPTS
        or OtpFailure.objects.filter(mobile=mobile, created_at__gt=now - timedelta(hours=1)).count()
        >= settings.OTP_MOBILE_FAILURE_LIMIT
    ):
        return reject(VerificationStatus.LIMITED)
    if not constant_time_compare(challenge.digest, code_digest(challenge.id, code)):
        challenge.attempts += 1
        challenge.save(update_fields=["attempts"])
        OtpFailure.objects.create(mobile=mobile, created_at=now)
        return reject(VerificationStatus.INVALID)
    challenge.closed = True
    challenge.save(update_fields=["closed"])
    user, _ = User.objects.select_for_update().get_or_create(
        mobile=mobile, defaults={"password": "!"}
    )
    if not user.is_active:
        return reject(VerificationStatus.INVALID)
    if user.mobile_verified_at is None:
        user.mobile_verified_at = now
        user.save(update_fields=["mobile_verified_at"])
    challenge.consumed_at = now
    challenge.save(update_fields=["consumed_at"])
    return user
