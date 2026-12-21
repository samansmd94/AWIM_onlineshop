import math
from datetime import timedelta
from functools import wraps
from posixpath import normpath
from urllib.parse import unquote, urlsplit

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.encoding import iri_to_uri
from django.utils.http import url_has_allowed_host_and_scheme, urlencode
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters, sensitive_variables
from django.views.decorators.http import require_http_methods, require_POST

from apps.catalog.templatetags.storefront import fa_number
from apps.notifications.sms import SmsUnavailable
from apps.shipping.models import Province

from . import address_service, otp
from .forms import AddressForm, OtpCodeForm, OtpRequestForm, ProfileForm, active_cities
from .models import OtpChallenge, User
from .session import CUSTOMER_BACKEND

OTP_SESSION = "customer_otp"


def customer_required(view):
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            query = urlencode({"next": request.get_full_path()})
            return redirect(f"{reverse('accounts:sign_in')}?{query}")
        return view(request, *args, **kwargs)

    return never_cache(wrapped)


def safe_next(target):
    if (
        target
        and target.startswith("/")
        and url_has_allowed_host_and_scheme(target, allowed_hosts=set(), require_https=True)
    ):
        path = normpath("/" + unquote(urlsplit(target).path).lstrip("/").replace(chr(92), "/"))
        admin_root = reverse("admin:index")
        if (
            path != admin_root.rstrip("/")
            and not path.startswith(admin_root)
            and path
            not in {
                reverse("accounts:sign_in").rstrip("/"),
                reverse("accounts:verify").rstrip("/"),
            }
        ):
            return iri_to_uri(target)
    return reverse("home")


def send(request, mobile, target, previous_id=None):
    challenge = otp.issue(mobile, otp.request_network_key(request), previous_id)
    request.session[OTP_SESSION] = {
        "id": str(challenge.pk),
        "mobile": mobile,
        "next": target,
    }


def retry_feedback(error):
    seconds = fa_number(error.retry_after)
    if error.cooldown_only:
        return _("You can resend the code in %(seconds)s seconds.") % {"seconds": seconds}
    return _("Code requests are temporarily limited. Try again in %(seconds)s seconds.") % {
        "seconds": seconds
    }


@never_cache
@require_http_methods(["GET", "POST"])
def sign_in(request):
    target = safe_next(request.POST.get("next") or request.GET.get("next"))
    if request.user.is_authenticated:
        return redirect(target)
    form = OtpRequestForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        previous = request.session.get(OTP_SESSION, {})
        mobile = form.cleaned_data["mobile"]
        try:
            send(request, mobile, target, previous.get("id"))
        except otp.SendLimited as error:
            form.add_error(None, retry_feedback(error))
        except SmsUnavailable:
            form.add_error(None, _("Sending a code is temporarily unavailable."))
        else:
            return redirect("accounts:verify")
    return render(request, "accounts/sign_in.html", {"form": form, "next": target})


def verification_page(request, pending, form, notice=None):
    challenge = OtpChallenge.objects.filter(pk=pending["id"], mobile=pending["mobile"]).first()
    if challenge is None:
        request.session.pop(OTP_SESSION, None)
        return redirect("accounts:sign_in")
    now = timezone.now()
    resend_at = challenge.created_at + timedelta(seconds=settings.OTP_RESEND_SECONDS)
    mobile = pending["mobile"]
    remaining = max(0, math.ceil((challenge.expires_at - now).total_seconds()))
    resend_wait = max(0, math.ceil((resend_at - now).total_seconds()))
    return render(
        request,
        "accounts/verify.html",
        {
            "form": form,
            "mobile": fa_number(f"{mobile[:4]}***{mobile[-2:]}"),
            "remaining": remaining,
            "resend_wait": resend_wait,
            "remaining_display": fa_number(remaining),
            "resend_display": fa_number(resend_wait),
            "next": pending["next"],
            "notice": notice,
        },
    )


@sensitive_post_parameters("code")
@sensitive_variables()
@never_cache
@require_http_methods(["GET", "POST"])
def verify(request):
    if request.user.is_authenticated and request.session.get(OTP_SESSION) is None:
        return redirect("accounts:dashboard")
    pending = request.session.get(OTP_SESSION)
    if pending is None:
        return redirect("accounts:sign_in")
    form = OtpCodeForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        result = otp.verify(
            pending["id"], pending["mobile"], form.cleaned_data["code"], detailed=True
        )
        if isinstance(result, User):
            request.session.pop(OTP_SESSION, None)
            login(request, result, backend=CUSTOMER_BACKEND)
            from apps.cart.services import MERGE_OWNER, recover_merge

            request.session[MERGE_OWNER] = result.pk
            recover_merge(request)
            messages.success(request, _("You have successfully signed in."))
            target = safe_next(pending["next"])
            if request.headers.get("X-OTP-Enhancement") == "1":
                return JsonResponse({"redirect": target})
            return redirect(target)
        feedback = {
            otp.VerificationStatus.INVALID: _("The entered code is invalid."),
            otp.VerificationStatus.EXPIRED: _("The code has expired. Request a new code."),
            otp.VerificationStatus.CLOSED: _(
                "This code can no longer be used. Request a new code."
            ),
            otp.VerificationStatus.LIMITED: _("Too many attempts. Please wait a moment."),
        }
        form.add_error("code", feedback[result])
    return verification_page(request, pending, form)


@never_cache
@require_POST
def resend(request):
    pending = request.session.get(OTP_SESSION)
    if pending is None:
        return redirect("accounts:sign_in")
    try:
        send(request, pending["mobile"], pending["next"], pending["id"])
    except otp.SendLimited as error:
        notice = retry_feedback(error)
    except SmsUnavailable:
        notice = _("Sending a code is temporarily unavailable.")
    else:
        return redirect("accounts:verify")
    return verification_page(request, pending, OtpCodeForm(), notice)


@customer_required
@require_http_methods(["GET"])
def confirm_sign_out(request):
    return render(request, "accounts/sign_out.html")


@require_POST
def sign_out(request):
    if request.user.is_authenticated:
        logout(request)
        messages.success(request, _("You have successfully signed out."))
    return redirect("home")


@customer_required
@require_http_methods(["GET", "POST"])
def profile(request):
    form = ProfileForm(
        request.POST if request.method == "POST" else None, instance=request.customer_identity
    )
    if request.method == "POST" and form.is_valid():
        profile_user = form.save(commit=False)
        profile_user.save(update_fields=form.fields)
        messages.success(request, _("Account information saved."))
        return redirect("accounts:profile")
    return render(request, "accounts/form.html", {"form": form, "title": _("Account information")})


@customer_required
@require_http_methods(["GET"])
def addresses(request):
    records = request.customer_identity.addresses.select_related("city__province")
    return render(request, "accounts/addresses.html", {"addresses": records})


@customer_required
@require_http_methods(["GET", "POST"])
def address_edit(request, pk=None):
    address = (
        get_object_or_404(request.customer_identity.addresses, pk=pk) if pk is not None else None
    )
    refresh = request.method == "POST" and "refresh_cities" in request.POST
    if refresh:
        initial = {
            name: request.POST.get(name, "") for name in AddressForm.base_fields if name != "city"
        }
        initial["city"] = None
        form = AddressForm(instance=address, initial=initial)
    else:
        data = request.POST if request.method == "POST" else None
        form = AddressForm(data, instance=address)
    if request.method == "POST" and not refresh and form.is_valid():
        address_service.save_address(request.customer_identity, form)
        messages.success(request, _("Address saved."))
        return redirect("accounts:addresses")
    title = _("Edit address") if address else _("Add address")
    return render(request, "accounts/form.html", {"form": form, "title": title, "geography": True})


@customer_required
@require_http_methods(["GET"])
def cities(request, province_id):
    province = get_object_or_404(Province, pk=province_id, is_active=True)
    return JsonResponse({"cities": list(active_cities(province).values("id", "name"))})


@customer_required
@require_http_methods(["GET", "POST"])
def address_delete(request, pk):
    if request.method == "POST":
        address_service.delete_address(request.customer_identity, pk)
        messages.success(request, _("Address deleted."))
        return redirect("accounts:addresses")
    address = get_object_or_404(request.customer_identity.addresses, pk=pk)
    return render(request, "accounts/address_delete.html", {"address": address})


@customer_required
@require_http_methods(["GET"])
def dashboard(request):
    return render(request, "accounts/dashboard.html")
