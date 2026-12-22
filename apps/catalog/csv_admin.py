from uuid import uuid4

from django.contrib import messages
from django.contrib.admin.models import LogEntry
from django.core import signing
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, connection, transaction
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import path
from django.utils.translation import gettext as _

from .models import Product
from .portability import export, parse, plan

SALT = "catalog.csv.v1"


class CsvAdmin:
    def get_urls(self):
        return [
            path("csv/", self.admin_site.admin_view(self.csv_view), name="catalog_product_csv")
        ] + super().get_urls()

    def csv_view(self, request):
        # Restricted to trusted catalog administrators until granular delegation is approved.
        if not request.user.is_superuser:
            raise PermissionDenied
        context = {**self.admin_site.each_context(request), "title": _("Catalog CSV")}
        if request.method == "GET" and request.GET.get("download"):
            products = self.get_queryset(request).exclude(status="archived")
            if request.GET["download"] == "template":
                products = products.none()
            elif request.GET.get("category"):
                products = products.filter(primary_category__slug=request.GET["category"])
            response = HttpResponse(export(products), content_type="text/csv; charset=utf-8")
            response["Content-Disposition"] = 'attachment; filename="catalog.csv"'
            return response
        if request.method == "POST":
            try:
                if "ticket" in request.POST:
                    user, batch, rows, digest, reason = signing.loads(
                        request.POST["ticket"], salt=SALT, max_age=900
                    )
                    if user != request.user.pk or request.POST.get("confirm") != "yes":
                        raise PermissionDenied
                    with transaction.atomic():
                        with connection.cursor() as cursor:
                            cursor.execute("SELECT pg_advisory_xact_lock(%s)", [503104])
                        if LogEntry.objects.filter(change_message__contains=batch).exists():
                            raise ValidationError(_("Catalog changed. Run a new preview."))
                        plan(
                            rows,
                            actor=request.user,
                            execute=True,
                            batch=batch,
                            reason=reason,
                            expected=digest,
                        )
                        for slug in sorted({r["slug"] for r in rows}):
                            product = Product.objects.get(slug=slug)
                            action = (
                                self.log_addition
                                if not next(r["product_id"] for r in rows if r["slug"] == slug)
                                else self.log_change
                            )
                            action(request, product, f"CSV {batch} · {reason}")
                    self.message_user(request, _("Imported %(count)s rows.") % {"count": len(rows)})
                    return redirect("admin:catalog_product_changelist")
                upload = request.FILES.get("catalog")
                reason = request.POST.get("reason", "").strip()
                if not reason or len(reason) > 250:
                    raise ValidationError(_("Enter a reason for the adjustment."))
                if not upload or upload.size > 512000:
                    raise ValidationError(_("Invalid CSV size or content."))
                rows = parse(upload.read())
                digest, summary = plan(rows, actor=request.user)
                context.update(
                    summary=summary,
                    rows=rows,
                    reason=reason,
                    ticket=signing.dumps(
                        [request.user.pk, uuid4().hex, rows, digest, reason],
                        salt=SALT,
                        compress=True,
                    ),
                )
            except ValidationError as exc:
                self.message_user(request, " ".join(exc.messages), messages.ERROR)
            except (signing.BadSignature, IntegrityError):
                self.message_user(request, _("Catalog changed. Run a new preview."), messages.ERROR)
        return render(request, "admin/catalog/csv.html", context)
