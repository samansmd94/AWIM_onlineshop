from uuid import UUID, uuid4

from django.contrib import messages
from django.contrib.admin.models import ADDITION, LogEntry
from django.core import signing
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import path
from django.utils import timezone, translation
from django.utils.decorators import method_decorator
from django.utils.translation import gettext as _
from django.views.decorators.http import require_http_methods, require_safe

from .copies import duplicate_product
from .models import Product
from .services import display_image
from .views import prepared, variant_options


class AuthoringAdmin:
    def get_urls(self):
        return [
            path(
                "<int:pk>/duplicate/",
                self.admin_site.admin_view(self.duplicate_view),
                name="catalog_product_duplicate",
            ),
            path(
                "<int:pk>/preview/",
                self.admin_site.admin_view(self.preview_view),
                name="catalog_product_preview",
            ),
        ] + super().get_urls()

    def source_product(self, request, pk):
        product = self.get_object(request, str(pk))
        if not product or not self.has_view_permission(request, product):
            raise PermissionDenied
        return product

    @method_decorator(require_http_methods(["GET", "POST"]))
    def duplicate_view(self, request, pk):
        source = self.source_product(request, pk)
        if not self.has_add_permission(request):
            raise PermissionDenied
        salt = "catalog.duplicate"
        if request.method == "POST":
            try:
                user, original, version, nonce = signing.loads(
                    request.POST.get("ticket", ""), salt=salt, max_age=900
                )
            except signing.BadSignature as exc:
                raise PermissionDenied from exc
            if (user, original) != (request.user.pk, pk) or request.POST.get("confirm") != "yes":
                raise PermissionDenied
            try:
                copy = duplicate_product(
                    pk,
                    nonce=UUID(nonce),
                    version=version,
                    # Check the durable receipt under the same source lock as creation.
                    already_used=lambda: LogEntry.objects.filter(
                        user_id=user, action_flag=ADDITION, change_message__contains=nonce
                    ).exists(),
                    on_created=lambda obj: self.log_addition(
                        request, obj, [{"added": {}, "duplicate_operation": nonce}]
                    ),
                )
            except (ValidationError, OSError, Product.DoesNotExist) as exc:
                self.message_user(
                    request,
                    " ".join(exc.messages)
                    if isinstance(exc, ValidationError)
                    else _("Copy failed. Check the product and its images."),
                    messages.ERROR,
                )
                return redirect("admin:catalog_product_changelist")
            self.message_user(request, _("Copied saved product to draft."), messages.SUCCESS)
            return redirect("admin:catalog_product_change", copy.pk)
        return render(
            request,
            "admin/catalog/duplicate.html",
            {
                **self.admin_site.each_context(request),
                "title": _("Duplicate product"),
                "source": source,
                "ticket": signing.dumps(
                    [request.user.pk, pk, source.updated_at.isoformat(), uuid4().hex], salt=salt
                ),
            },
        )

    @method_decorator(require_safe)
    def preview_view(self, request, pk):
        self.source_product(request, pk)
        lang = request.GET.get("lang", "fa")
        if lang not in {"fa", "en"}:
            raise Http404
        with translation.override(lang):
            product = prepared(Product.objects.all()).get(pk=pk)
            response = render(
                request,
                "catalog/detail.html",
                {
                    "product": product,
                    "private_preview": True,
                    "variants": variant_options(product, timezone.now()),
                    "gallery": product.images.all(),
                    "cover": display_image(product) or next(iter(product.images.all()), None),
                    "specifications": product.specification_set.select_related("value__attribute"),
                },
            )
        response["X-Robots-Tag"] = "noindex, nofollow, noarchive"
        response["Content-Language"] = lang
        return response
