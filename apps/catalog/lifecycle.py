"""Product Admin lifecycle actions. Signed confirmations bind the exact saved selection."""

from collections import Counter

from django.contrib import admin, messages
from django.core import signing
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import prefetch_related_objects
from django.http import HttpResponseNotAllowed
from django.shortcuts import redirect
from django.template.response import TemplateResponse
from django.urls import reverse
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy

from .models import Product
from .services import can_restore, restore_archived_product, set_status
from .templatetags.storefront import fa_number

SALT = "catalog.lifecycle.v1"
Status = Product.Status
LABELS = {
    "restore": gettext_lazy("Restore to draft"),
    "archive": gettext_lazy("Archive product"),
    "publish": gettext_lazy("Publish product"),
    "draft": gettext_lazy("Return to draft"),
}
TARGET = {"archive": Status.ARCHIVED, "publish": Status.PUBLISHED, "draft": Status.DRAFT}


def history(old, new, source):
    return _("%(source)s · %(old)s → %(new)s") % {
        "source": source,
        "old": Status(old).label,
        "new": Status(new).label,
    }


def snapshot(products):
    return [[p.pk, p.updated_at.isoformat()] for p in products]


class LifecycleAdmin:
    def has_restore_permission(self, request):
        return can_restore(request.user) and self.has_change_permission(request)

    def lifecycle_controls(self, request, product):
        if product.status == Status.ARCHIVED:
            if not self.has_restore_permission(request) or not self.has_view_permission(
                request, product
            ):
                return {}
            actions = ["restore"]
        elif self.has_change_permission(request, product):
            actions = ["publish" if product.status == Status.DRAFT else "draft", "archive"]
        else:
            return {}
        return {
            LABELS[key]: self.ticket(request, key, snapshot([product]), True, False)
            for key in actions
        }

    def ticket(self, request, action, rows, single, confirmed):
        return signing.dumps(
            [request.user.pk, action, rows, single, confirmed], salt=SALT, compress=True
        )

    def lifecycle_view(self, request):
        if request.method != "POST":
            return HttpResponseNotAllowed(["POST"])
        try:
            user, action, rows, single, confirmed = signing.loads(
                request.POST.get("ticket", ""), salt=SALT, max_age=900
            )
        except signing.BadSignature as exc:
            raise PermissionDenied(
                _("Invalid or expired confirmation. Reload the product list.")
            ) from exc
        if user != request.user.pk or not self.has_change_permission(request):
            raise PermissionDenied
        if action == "restore" and (not single or not self.has_restore_permission(request)):
            raise PermissionDenied
        if confirmed:
            if request.POST.get("confirm") != "yes" or "_selected_action" in request.POST:
                raise PermissionDenied
        else:
            if not single or (action != "restore" and request.POST.get("discard") != "yes"):
                raise PermissionDenied
            if action in ("restore", "archive"):
                product = self.get_object(request, str(rows[0][0]))
                if not product or not self.has_view_permission(request, product):
                    raise PermissionDenied
                return self.confirm_lifecycle(request, action, [product], True, rows)
        self.run_lifecycle(request, action, rows, single)
        if single and self.get_queryset(request).filter(pk=rows[0][0]).exists():
            return redirect("admin:catalog_product_change", rows[0][0])
        return redirect("admin:catalog_product_changelist")

    def confirm_lifecycle(self, request, action, products, single=False, rows=None):
        products = list(products)
        visible = [p for p in products if self.has_view_permission(request, p)]
        if rows is None:
            # Never serialize inaccessible identifiers or allow later permission
            # changes to expand the selection shown on the confirmation page.
            rows = snapshot(visible) + [[None, None]] * (len(products) - len(visible))
        draft_counts = None
        if action == "draft":
            counts = Counter(p.status for p in visible)
            draft_counts = {
                "published": fa_number(counts[Status.PUBLISHED]),
                "archived": fa_number(counts[Status.ARCHIVED]),
                "draft": fa_number(counts[Status.DRAFT]),
                "denied": fa_number(len(rows) - len(visible)),
            }
        return TemplateResponse(
            request,
            "admin/catalog/archive.html",
            {
                **self.admin_site.each_context(request),
                "title": _("Confirm returning products to draft")
                if draft_counts
                else LABELS[action],
                "draft_counts": draft_counts,
                "restore": action == "restore",
                "products": visible,
                "ticket": self.ticket(request, action, rows, single, True),
                "cancel_url": reverse("admin:catalog_product_change", args=[products[0].pk])
                if single
                else reverse("admin:catalog_product_changelist"),
            },
        )

    @transaction.atomic
    def apply_lifecycle(self, request, action, pk, version, single, expected=None):
        # One product per transaction. Never lock orders or variants in reverse order.
        p = (
            self.get_queryset(request)
            .select_related(None)
            .prefetch_related(None)
            .select_for_update()
            .get(pk=pk)
        )
        if not self.has_view_permission(request, p):
            raise PermissionDenied
        if p.updated_at.isoformat() != version:
            return "conflict"
        old = p.status
        if action == "draft" and not single:
            if old != expected:
                return "conflict"
            if expected == Status.ARCHIVED:
                action = "restore"
            elif expected not in (Status.DRAFT, Status.PUBLISHED):
                return "ineligible"
        source = _("Product page") if single else _("Product list")
        if action == "restore":
            if not self.has_restore_permission(request):
                raise PermissionDenied
            if old != Status.ARCHIVED:
                return "ineligible"
            changed = restore_archived_product(pk, actor=request.user, expected_version=version)
            source = f"{source} · {LABELS[action]}"
        else:
            if old == Status.ARCHIVED:
                return "unchanged" if action == "archive" else "ineligible"
            if not self.has_change_permission(request, p):
                raise PermissionDenied
            if old == TARGET[action]:
                return "unchanged"
            changed = set_status(pk, TARGET[action])
        self.log_change(request, changed, history(old, changed.status, source))
        return "restored" if action == "restore" and not single else "changed"

    def run_lifecycle(self, request, action, rows, single=False):
        counts = Counter()
        details = []
        for pk, version, *expected in rows:
            if pk is None:
                counts["denied"] += 1
                continue
            try:
                outcome = self.apply_lifecycle(request, action, pk, version, single, *expected)
            except Product.DoesNotExist:
                outcome = "conflict"
            except PermissionDenied:
                outcome = "denied"
            except ValidationError as exc:
                outcome = "invalid"
                if len(details) < 4:
                    details.append(f"#{fa_number(pk)} — {' '.join(exc.messages)[:300]}")
            counts[outcome] += 1
            if outcome in {"unchanged", "ineligible"} and len(details) < 4:
                label = (
                    _("Already in requested state")
                    if outcome == "unchanged"
                    else _("Ineligible product")
                )
                details.append(f"#{fa_number(pk)} — {label}")
        values = {
            key: fa_number(counts[key])
            for key in ("changed", "unchanged", "denied", "invalid", "conflict", "ineligible")
        }
        values.update(total=fa_number(len(rows)), action=LABELS[action])
        summary = (
            _(
                "%(action)s · Total %(total)s · Changed %(changed)s · Unchanged %(unchanged)s "
                "· Ineligible %(ineligible)s · Denied %(denied)s · Invalid %(invalid)s "
                "· Missing or stale %(conflict)s"
            )
            % values
        )
        if action == "draft" and not single:
            values["restored"] = fa_number(counts["restored"])
            summary = (
                _(
                    "Selected %(total)s · Returned %(changed)s · Restored %(restored)s · "
                    "Already draft %(unchanged)s · Denied %(denied)s · Ineligible %(ineligible)s · "
                    "Invalid %(invalid)s · Missing or stale %(conflict)s"
                )
                % values
            )
            if counts["denied"]:
                summary += " " + _(
                    "Returning archived items requires both change and restoration permissions."
                )
        elif counts["ineligible"]:
            summary += " " + (
                _("Only archived products can be restored.")
                if action == "restore"
                else _(
                    "Archived products require separate authorized restoration "
                    "before editing or publishing."
                )
            )
        level = (
            messages.SUCCESS
            if counts["changed"] + counts["restored"] == len(rows) and rows
            else messages.WARNING
        )
        self.message_user(request, summary, level)
        for detail in details:
            self.message_user(request, detail, messages.WARNING)

    @admin.action(description=gettext_lazy("Publish products"), permissions=["change"])
    def publish(self, request, queryset):
        self.run_lifecycle(
            request,
            "publish",
            snapshot(queryset.select_related(None).prefetch_related(None).only("pk", "updated_at")),
        )

    @admin.action(description=gettext_lazy("Return to draft"), permissions=["change"])
    def draft(self, request, queryset):
        # Bind the operation to the original state. Never upgrade a denied row
        # if permissions change while confirmation is open.
        rows = []
        visible = []
        needs_confirmation = False
        can_restore_selection = self.has_restore_permission(request)
        for product in queryset.select_related(None).prefetch_related(None):
            archived = product.status == Status.ARCHIVED
            allowed = (
                can_restore_selection if archived else self.has_change_permission(request, product)
            )
            if not allowed or not self.has_view_permission(request, product):
                rows.append([None, None, None])
                continue
            visible.append(product)
            rows.append([product.pk, product.updated_at.isoformat(), product.status])
            needs_confirmation |= archived
        if needs_confirmation:
            # Confirmation displays catalog_sku, which may use the simple variant.
            prefetch_related_objects(visible, "variants")
            return self.confirm_lifecycle(request, "draft", visible, rows=rows)
        self.run_lifecycle(request, "draft", rows)

    @admin.action(description=gettext_lazy("Archive products"), permissions=["change"])
    def archive(self, request, queryset):
        return self.confirm_lifecycle(request, "archive", queryset)
