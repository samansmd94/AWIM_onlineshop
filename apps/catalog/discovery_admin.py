from django.conf import settings
from django.contrib import admin
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.shortcuts import render
from django.utils import timezone
from django.utils.translation import gettext as _
from django.views.decorators.http import require_safe

from apps.orders.dates import jalali_datetime

from .discovery import inspect_catalog
from .models import Product


@require_safe
def diagnostics(request):
    if not request.user.has_perms(["catalog.view_product", "catalog.view_variant"]):
        raise PermissionDenied
    context = {**admin.site.each_context(request), "title": _("Torob readiness")}
    if settings.TOROB_MODE == "local":
        labels = {
            "status": _("Discovery: status"),
            "demo": _("Discovery: demo"),
            "selling": _("Discovery: selling"),
            "suspended": _("Discovery: suspended"),
            "hidden": _("Discovery: hidden"),
            "title": _("Discovery: title"),
            "url": _("Discovery: url"),
            "image": _("Discovery: image"),
            "category": _("Discovery: category"),
            "variant": _("Discovery: variant"),
            "sku": _("Discovery: sku"),
            "price": _("Discovery: price"),
        }
        page = Paginator(Product.objects.order_by("pk"), 25).get_page(request.GET.get("page"))
        rows = [
            (row, [labels[key] for key in row.reasons]) for row in inspect_catalog(page.object_list)
        ]
        context.update(rows=rows, page=page, checked=jalali_datetime(timezone.now()))
    return render(request, "admin/catalog/discovery.html", context)
