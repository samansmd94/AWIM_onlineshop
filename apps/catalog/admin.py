from django import forms
from django.contrib import admin, messages
from django.contrib.admin.helpers import ACTION_CHECKBOX_NAME
from django.core import signing
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Exists, F, OuterRef, Prefetch
from django.shortcuts import redirect
from django.template.response import TemplateResponse
from django.urls import path, reverse
from django.utils import timezone
from django.utils.html import format_html
from django.utils.translation import gettext, gettext_lazy

from apps.orders.services import available, with_reserved

from .authoring import AuthoringAdmin
from .bilingual import BilingualFields, TranslationFilter, missing_english
from .csv_admin import CsvAdmin
from .departments import FORMER_JEWELRY_ROOT, JEWELRY_ROOT, obsolete_jewelry_ids
from .images import optimized_image
from .lifecycle import LifecycleAdmin, history
from .models import (
    Attribute,
    AttributeValue,
    Category,
    CommercialChange,
    DepartmentPresentation,
    Discount,
    Product,
    ProductImage,
    Specification,
    Variant,
    normalized,
)
from .readiness import assess_product
from .services import (
    adjust_stock,
    assign_parent_sku,
    catalog_product_deletion_blockers,
    delete_catalog_product,
    display_image,
    effective_price,
    price_range,
    reconfigure_variant,
    save_variant,
    set_status,
    stock_status,
)

LABELS = {
    "out": gettext_lazy("Out of stock"),
    "low": gettext_lazy("Low stock"),
    "in": gettext_lazy("In stock"),
}


def admin_obsolete_jewelry_ids(queryset):
    categories = list(queryset)
    if not any(row.slug in {JEWELRY_ROOT, FORMER_JEWELRY_ROOT} for row in categories):
        return set()
    return obsolete_jewelry_ids(categories, preserve_former_root=True)


class ProtectedAdmin(admin.ModelAdmin):
    def has_delete_permission(self, request, obj=None):
        return False


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            blocked = {self.instance.pk}
            parents = list(Category.objects.values_list("pk", "parent_id"))
            while True:
                descendants = {pk for pk, parent in parents if parent in blocked}
                if descendants <= blocked:
                    break
                blocked.update(descendants)
            self.fields["parent"].queryset = Category.objects.exclude(pk__in=blocked)
        self.fields["parent"].error_messages["invalid_choice"] = gettext_lazy(
            "A category cannot be its own parent or a descendant; cycles are not permitted."
        )


@admin.register(Category)
class CategoryAdmin(BilingualFields, admin.ModelAdmin):
    form = CategoryForm
    list_display = ("name", "parent", "active", "position")
    list_select_related = ("parent",)
    list_filter = ("active", "parent")
    search_fields = ("name", "slug")

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return queryset.exclude(pk__in=admin_obsolete_jewelry_ids(queryset))

    @transaction.atomic
    def changeform_view(self, request, object_id=None, form_url="", extra_context=None):
        if request.method == "POST":
            list(Category.objects.order_by("pk").select_for_update().values_list("pk", flat=True))
        return super().changeform_view(request, object_id, form_url, extra_context)


class AttributeValueFormSet(forms.BaseInlineFormSet):
    def clean(self):
        super().clean()
        names = [
            normalized(form.cleaned_data["name"])
            for form in self.forms
            if getattr(form, "cleaned_data", {}).get("name")
        ]
        if len(set(names)) != len(names):
            raise ValidationError(gettext_lazy("Attribute values must not be duplicated."))


class AttributeValueInline(BilingualFields, admin.TabularInline):
    formset = AttributeValueFormSet
    model = AttributeValue
    extra = 1
    can_delete = False


@admin.register(Attribute)
class AttributeAdmin(BilingualFields, admin.ModelAdmin):
    inlines = (AttributeValueInline,)
    search_fields = ("name",)


@admin.register(AttributeValue)
class AttributeValueAdmin(BilingualFields, admin.ModelAdmin):
    def get_model_perms(self, request):
        return {}

    list_display = ("name", "attribute")
    list_select_related = ("attribute",)
    list_filter = ("attribute",)
    search_fields = ("name", "attribute__name")


class AdjustmentForm(forms.ModelForm):
    adjustment_reason = forms.CharField(
        label=gettext_lazy("Adjustment reason"), required=False, max_length=250
    )
    confirm_price = forms.BooleanField(
        label=gettext_lazy("Confirm regular price change"), required=False
    )

    def clean(self):
        data = super().clean()
        if not self.instance.pk:
            return data
        if isinstance(self.instance, Product):
            if self.instance.kind != "simple":
                return data
            variant = self.instance.variants.first()
            price, quantity = data.get("simple_price"), data.get("simple_stock")
        else:
            variant = self.instance
            price, quantity = data.get("price"), data.get("quantity")
        if variant:
            changed = price is not None and price != variant.price
            if changed and not data.get("confirm_price"):
                self.add_error("confirm_price", gettext_lazy("Confirm regular price change"))
            if (changed or quantity is not None and quantity != variant.stock) and not data.get(
                "adjustment_reason"
            ):
                self.add_error(
                    "adjustment_reason", gettext_lazy("Enter a reason for the adjustment.")
                )
        return data


def save_commercial_item(variant, values, data, quantity, actor):
    initial = not variant.pk
    metadata = dict(
        actor=actor,
        reason=gettext("Initial inventory") if initial else data.get("adjustment_reason", ""),
        source="admin",
    )
    save_variant(variant, values, **metadata)
    if quantity is not None:
        adjust_stock(variant.pk, quantity=quantity, initial=initial, **metadata)


class ProductForm(AdjustmentForm):
    descriptive_values = forms.ModelMultipleChoiceField(
        label=gettext_lazy("Saved descriptive specifications"),
        queryset=AttributeValue.objects.select_related("attribute"),
        required=False,
    )
    descriptive_present = forms.BooleanField(required=False, initial=True, widget=forms.HiddenInput)

    parent_code = forms.CharField(label=gettext_lazy("Product code"), required=False, max_length=64)
    publication = forms.ChoiceField(
        label=gettext_lazy("Publication status"), choices=Product.Status.choices, required=False
    )
    confirm_archive = forms.BooleanField(
        label=gettext_lazy("I confirm product archival"), required=False
    )
    simple_price = forms.IntegerField(
        label=gettext_lazy("Base price (Toman)"),
        min_value=1,
        max_value=9223372036854775807,
        required=False,
    )
    simple_stock = forms.IntegerField(
        label=gettext_lazy("Stock"), min_value=0, max_value=2147483647, required=False
    )
    simple_threshold = forms.IntegerField(
        label=gettext_lazy("Low stock threshold"), min_value=0, max_value=2147483647, required=False
    )

    class Meta:
        model = Product
        exclude = (
            "categories",
            "variation_attributes",
            "status",
            "published_at",
            "demo_key",
            "kind",
            "featured",
        )
        labels = {"primary_category": gettext_lazy("Category")}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        product = self.instance
        # Django excludes model fields from the form for view-only archived products.
        if category := self.fields.get("primary_category"):
            obsolete = admin_obsolete_jewelry_ids(category.queryset)
            obsolete.discard(product.primary_category_id)
            category.queryset = category.queryset.exclude(pk__in=obsolete)
        self.fields["descriptive_values"].widget = AttributeSelectMultiple(
            choices=self.fields["descriptive_values"].choices
        )
        if product.pk:
            self.initial["descriptive_values"] = AttributeValue.objects.filter(
                specification__product=product
            )
        self.initial["publication"] = product.status
        self.initial["selling_enabled"] = product.selling_enabled
        if product.pk:
            self.initial["parent_code"] = product.catalog_sku
            self.fields["parent_code"].widget.attrs["dir"] = "ltr"
            if product.kind == Product.Kind.SIMPLE:
                variant = product.variants.first()
                if variant:
                    self.initial.update(
                        simple_price=variant.price, simple_threshold=variant.low_stock_threshold
                    )
                    self.fields["simple_stock"].help_text = gettext("Current stock: %(stock)s") % {
                        "stock": variant.stock
                    }

        self.fields["parent_code"].widget.attrs["dir"] = "ltr"

    def clean(self):
        data = super().clean()
        values = data.get("descriptive_values")
        if data.get("descriptive_present") and values is not None:
            attributes = [value.attribute_id for value in values]
            if len(attributes) != len(set(attributes)):
                self.add_error(
                    "descriptive_values",
                    gettext_lazy("Select only one value for each descriptive attribute."),
                )
        status = data.get("publication") or self.instance.status
        if status == Product.Status.ARCHIVED and not data.get("confirm_archive"):
            self.add_error("confirm_archive", gettext_lazy("Select confirmation to archive."))
        primary = data.get("primary_category")
        if primary and status == Product.Status.PUBLISHED:
            if not primary.hierarchy_active():
                self.add_error(
                    "primary_category", gettext_lazy("The category and its parents must be active.")
                )
        return data


PERSIAN_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def show_price(price):
    effective = f"{price.effective:,}".translate(PERSIAN_DIGITS)
    if price.discount_amount:
        original = f"{price.original:,}".translate(PERSIAN_DIGITS)
        return format_html(
            gettext("{original} {effective} Toman"),
            original=format_html('<del class="catalog-original">{}</del>', original),
            effective=format_html('<strong class="catalog-effective">{}</strong>', effective),
        )
    return format_html(gettext("{price} Toman"), price=effective)


class ProductStockFilter(admin.SimpleListFilter):
    title = gettext_lazy("Product stock status")
    parameter_name = "product_stock"

    def lookups(self, request, model_admin):
        return tuple(LABELS.items())

    def queryset(self, request, queryset):
        variants = with_reserved(
            Variant.objects.filter(product_id=OuterRef("pk"), active=True)
        ).filter(stock__gt=F("reserved_count"))
        normal = Exists(variants.filter(stock__gt=F("low_stock_threshold") + F("reserved_count")))
        stocked = Exists(variants)
        if self.value() == "in":
            return queryset.filter(normal)
        if self.value() == "low":
            return queryset.filter(stocked, ~normal)
        if self.value() == "out":
            return queryset.filter(~stocked)
        return queryset


@admin.register(Product)
class ProductAdmin(CsvAdmin, BilingualFields, AuthoringAdmin, LifecycleAdmin, ProtectedAdmin):
    form = ProductForm
    readonly_fields = (
        "published_at",
        "created_at",
        "updated_at",
        "prices",
        "inventory",
        "availability",
    )
    change_form_template = "admin/catalog/product/change_form.html"
    delete_confirmation_template = "admin/catalog/product/delete_confirmation.html"

    def has_delete_permission(self, request, obj=None):
        return admin.ModelAdmin.has_delete_permission(self, request, obj)

    def get_actions(self, request):
        actions = super().get_actions(request)
        actions.pop("delete_selected", None)
        return actions

    def deletion_permissions(self, request, product):
        return [
            model._meta.verbose_name
            for model, rows in (
                (Variant, product.variants),
                (Discount, product.discounts),
                (ProductImage, product.images),
            )
            if rows.exists()
            and not request.user.has_perm(f"catalog.delete_{model._meta.model_name}")
        ]

    def deletion_blockers(self, product):
        return catalog_product_deletion_blockers(
            product,
            list(product.variants.all()),
            list(product.discounts.all()),
            list(product.images.all()),
            detach_history=True,
        )

    @admin.display(description=gettext_lazy("Action"))
    def delete_link(self, product):
        return format_html(
            '<a href="{}">{}</a>',
            reverse("admin:catalog_product_delete", args=[product.pk]),
            gettext("Delete product"),
        )

    @admin.display(description=gettext_lazy("English catalog content"))
    def translation_status(self, obj):
        return gettext("Translation needed") if obj.translation_missing else gettext("Translated")

    def get_list_display(self, request):
        fields = super().get_list_display(request)
        return (*fields, "delete_link") if self.has_delete_permission(request) else fields

    @admin.action(description=gettext_lazy("Delete selected products"), permissions=["delete"])
    @transaction.atomic
    def delete_selected_products(self, request, queryset):
        confirmed = request.POST.get("confirm_delete") == "yes"
        selected_ids = list(queryset.values_list("pk", flat=True).distinct())
        products = Product.objects.filter(pk__in=selected_ids).order_by("pk")
        if confirmed:
            products = products.select_for_update(of=("self",))
        eligible, protected, forbidden = [], [], []
        for product in products:
            if not self.has_delete_permission(request, product) or self.deletion_permissions(
                request, product
            ):
                forbidden.append(product)
            elif self.deletion_blockers(product):
                protected.append(product)
            else:
                eligible.append(product)
        selection = [
            [product.pk for product in group] for group in (eligible, protected, forbidden)
        ]
        if confirmed:
            try:
                approved = signing.loads(
                    request.POST.get("deletion_plan", ""), salt="catalog.bulk-deletion", max_age=900
                )
            except signing.BadSignature:
                approved = None
            if approved != [request.user.pk, selection]:
                self.message_user(
                    request,
                    gettext_lazy("The list has changed. Review deletion again."),
                    messages.ERROR,
                )
            elif eligible:
                try:
                    with transaction.atomic():
                        self.log_deletions(request, eligible)
                        for product in eligible:
                            delete_catalog_product(product.pk, detach_history=True)
                except ValidationError:
                    self.message_user(
                        request,
                        gettext_lazy("Product dependencies changed. No products were deleted."),
                        messages.ERROR,
                    )
                else:
                    self.message_user(
                        request,
                        gettext("%(count)s products deleted.") % {"count": len(eligible)},
                        messages.SUCCESS,
                    )
                return None
        return TemplateResponse(
            request,
            "admin/catalog/product/delete_selected.html",
            {
                **self.admin_site.each_context(request),
                "opts": self.opts,
                "title": gettext_lazy("Delete selected products"),
                "eligible": eligible,
                "protected_products": protected,
                "forbidden": forbidden,
                "selected": [pk for group in selection for pk in group],
                "checkbox_name": ACTION_CHECKBOX_NAME,
                "deletion_plan": signing.dumps(
                    [request.user.pk, selection], salt="catalog.bulk-deletion"
                ),
            },
        )

    @transaction.atomic
    def delete_view(self, request, object_id, extra_context=None):
        product = self.get_object(request, object_id)
        if not product or not self.has_delete_permission(request, product):
            raise PermissionDenied
        if request.method == "POST":
            product = Product.objects.select_for_update().get(pk=product.pk)
        permissions = self.deletion_permissions(request, product)
        error = None
        blockers = self.deletion_blockers(product)
        can_archive = (
            bool(blockers)
            and product.status != Product.Status.ARCHIVED
            and self.has_change_permission(request, product)
        )
        if request.method == "POST" and request.POST.get("confirm_archive") == "yes":
            if not can_archive:
                raise PermissionDenied
            set_status(product.pk, Product.Status.ARCHIVED)
            self.log_change(
                request,
                product,
                history(product.status, Product.Status.ARCHIVED, gettext("Deletion page")),
            )
            self.message_user(request, gettext_lazy("Product archived."), messages.SUCCESS)
            return redirect("admin:catalog_product_changelist")
        if request.method == "POST" and request.POST.get("post") == "yes":
            if permissions:
                raise PermissionDenied
            try:
                with transaction.atomic():
                    self.log_deletions(request, [product])
                    delete_catalog_product(product.pk, detach_history=True)
            except ValidationError as exc:
                error = " ".join(exc.messages)
            else:
                self.message_user(request, gettext_lazy("Product successfully deleted."))
                return redirect("admin:catalog_product_changelist")
        return TemplateResponse(
            request,
            self.delete_confirmation_template,
            {
                **self.admin_site.each_context(request),
                "title": gettext_lazy("Delete product"),
                "object": product,
                "opts": self.opts,
                "object_name": gettext_lazy("Product"),
                "perms_lacking": permissions,
                "protected": [error] if error else blockers,
                "can_archive": can_archive,
            },
        )

    def get_urls(self):
        return [
            path(
                "lifecycle/",
                self.admin_site.admin_view(self.lifecycle_view),
                name="catalog_product_lifecycle",
            ),
            path(
                "<path:object_id>/reconfigure/",
                self.admin_site.admin_view(self.reconfigure_view),
                name="catalog_product_reconfigure",
            ),
        ] + super().get_urls()

    def reconfigure_view(self, request, object_id):
        product = self.get_object(request, object_id)
        if (
            not product
            or not self.has_change_permission(request, product)
            or not request.user.has_perm("catalog.change_variant")
        ):
            raise PermissionDenied
        form = ReconfigureForm(request.POST if request.method == "POST" else None, product=product)
        if request.method == "POST" and form.is_valid():
            try:
                reconfigure_variant(
                    product.pk,
                    form.cleaned_data["variant"].pk,
                    form.cleaned_data["values"],
                    form.cleaned_data["confirm"],
                )
            except ValidationError as error:
                form.add_error(None, error)
            else:
                self.message_user(
                    request,
                    gettext_lazy(
                        "Product combination changed while preserving its identifier and stock."
                    ),
                )
                return redirect("admin:catalog_product_change", product.pk)
        return TemplateResponse(
            request,
            "admin/catalog/product/reconfigure.html",
            {
                **self.admin_site.each_context(request),
                "title": gettext_lazy("Correct product combination or type"),
                "product": product,
                "form": form,
                "variants": product.variants.all(),
            },
        )

    class Media:
        css = {"all": ("catalog/admin.css",)}
        js = ("catalog/admin.js",)

    list_display = (
        "title",
        "parent_sku",
        "translation_status",
        "status",
        "cover_preview",
        "prices",
        "inventory",
        "availability",
    )
    list_filter = (
        "status",
        "selling_enabled",
        "kind",
        "primary_category",
        ProductStockFilter,
        TranslationFilter,
    )
    search_fields = ("title", "title_en", "slug", "reserved_sku", "variants__sku")
    actions = ("publish", "draft", "archive", "delete_selected_products")
    fieldsets = (
        (
            gettext_lazy("Product information"),
            {
                "fields": (
                    "title",
                    "title_en",
                    "slug",
                    "primary_category",
                    "parent_code",
                    "summary",
                    "summary_en",
                    "description",
                    "description_en",
                    "seo_title",
                    "seo_title_en",
                    "seo_description",
                    "seo_description_en",
                )
            },
        ),
        (
            gettext_lazy("Descriptive attributes"),
            {
                "fields": ("descriptive_values", "descriptive_present"),
                "classes": ("catalog-descriptive",),
            },
        ),
        (
            gettext_lazy("Pricing and inventory"),
            {
                "fields": (
                    "simple_price",
                    "simple_stock",
                    "adjustment_reason",
                    "confirm_price",
                    "simple_threshold",
                    "prices",
                    "inventory",
                ),
                "classes": ("catalog-pricing",),
            },
        ),
        (
            gettext_lazy("Publication and selling status"),
            {
                "fields": (
                    "publication",
                    "selling_enabled",
                    "confirm_archive",
                    "published_at",
                    "availability",
                ),
                "classes": ("catalog-publication",),
            },
        ),
    )

    def changeform_view(self, request, object_id=None, form_url="", extra_context=None):
        try:
            with transaction.atomic():
                if request.method == "POST" and object_id:
                    product = self.get_object(request, object_id)
                    if product:
                        request.previous_product_status = (
                            Product.objects.select_for_update().get(pk=product.pk).status
                        )
                return super().changeform_view(request, object_id, form_url, extra_context)
        except ValidationError as error:
            request.catalog_save_error = error
            return super().changeform_view(request, object_id, form_url, extra_context)

    def get_form(self, request, obj=None, change=False, **kwargs):
        base = super().get_form(request, obj, change=change, **kwargs)
        error = getattr(request, "catalog_save_error", None)
        if error is None:
            return base

        class RejectedForm(base):
            def clean(self):
                data = super().clean()
                if hasattr(error, "error_dict"):
                    for field, errors in error.error_dict.items():
                        self.add_error(field if field in self.fields else "publication", errors)
                else:
                    self.add_error(None, error)
                return data

        return RejectedForm

    def has_change_permission(self, request, obj=None):
        return super().has_change_permission(request, obj) and (
            obj is None or obj.status != Product.Status.ARCHIVED
        )

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .select_related("primary_category")
            .annotate(translation_missing=missing_english())
            .prefetch_related(
                Prefetch("variants", queryset=with_reserved(Variant.objects.all())),
                "discounts__variants",
                "images",
            )
        )

    def render_change_form(self, request, context, add=False, change=False, form_url="", obj=None):
        if change and obj and self.has_view_or_change_permission(request, obj):
            context["controls"] = self.lifecycle_controls(request, obj)
            context["readiness"] = assess_product(
                obj.pk,
                show_inventory=request.user.has_perm("catalog.view_variant")
                or request.user.has_perm("catalog.change_variant"),
            )
        return super().render_change_form(request, context, add, change, form_url, obj)

    @admin.display(description=gettext_lazy("Product code"))
    def parent_sku(self, product):
        return product.catalog_sku

    @admin.display(description=gettext_lazy("Selling status"))
    def availability(self, product):
        if product and product.development_preview:
            return gettext_lazy("Development preview")
        if not product or product.status != Product.Status.PUBLISHED:
            return product.get_status_display() if product else "—"
        if not product.selling_enabled:
            return gettext_lazy("Selling disabled")
        return (
            gettext_lazy("In stock")
            if any(v.active and available(v) > 0 for v in product.variants.all())
            else gettext_lazy("Out of stock")
        )

    @admin.display(description=gettext_lazy("Image"))
    def cover_preview(self, product):
        image = display_image(product)
        if not image and product.status == Product.Status.DRAFT:
            image = next(
                (row for row in product.images.all() if not row.variant_id and row.file), None
            )
        if image and image.file:
            return format_html(
                '<img class="catalog-thumb" src="{}" alt="{}" width="56" height="56">',
                image.file.url,
                image.alt,
            )
        return gettext_lazy("No image")

    @admin.display(description=gettext_lazy("Price (Toman)"))
    def prices(self, product):
        bounds = price_range(product) if product and product.pk else None
        if not bounds:
            return "—"
        low, high = bounds
        return (
            show_price(low)
            if low == high
            else format_html(gettext("{low} to {high}"), low=show_price(low), high=show_price(high))
        )

    @admin.display(description=gettext_lazy("Stock"))
    def inventory(self, product):
        variants = list(product.variants.all()) if product and product.pk else []
        return gettext(
            "Physical stock: %(stock)s | Active reservations: %(reserved)s | "
            "Purchasable stock: %(available)s"
        ) % {
            "stock": sum(v.stock for v in variants),
            "reserved": sum(v.reserved_count for v in variants),
            "available": sum(available(v) for v in variants if v.active),
        }

    def log_change(self, request, obj, message):
        # Augment Django's existing form event rather than writing a second entry.
        if isinstance(message, list) and hasattr(request, "previous_product_status"):
            new = request.POST.get("publication") or request.previous_product_status
            if new != request.previous_product_status:
                message.append(
                    {
                        "changed": {
                            "fields": [
                                history(
                                    request.previous_product_status, new, gettext("Product form")
                                )
                            ]
                        }
                    }
                )
        return super().log_change(request, obj, message)

    def save_model(self, request, obj, form, change):
        if change:
            from apps.store.models import FormerSlug

            original = Product.objects.select_for_update().get(pk=obj.pk)
            if original.slug != obj.slug:
                FormerSlug.objects.update_or_create(
                    slug=original.slug,
                    defaults={"product_id": obj.pk, "original_created_at": original.created_at},
                )
        super().save_model(request, obj, form, change)

    def save_related(self, request, form, formsets, change):
        form.save_m2m()
        product = form.instance
        data = form.cleaned_data
        final_status = data.get("publication") or product.status
        if final_status == Product.Status.ARCHIVED:
            assign_parent_sku(product)
            set_status(product.pk, final_status)
            for formset in formsets:
                formset.new_objects = []
                formset.changed_objects = []
                formset.deleted_objects = []
            return
        if product.status == Product.Status.PUBLISHED:
            Product.objects.filter(pk=product.pk).update(status=Product.Status.DRAFT)
            product.status = Product.Status.DRAFT
        if data.get("descriptive_present"):
            values = data["descriptive_values"]
            Specification.objects.filter(product=product).exclude(value__in=values).delete()
            for value in values:
                Specification.objects.get_or_create(product=product, value=value)
        dimensions = set(product.variation_attributes.values_list("pk", flat=True))
        existing = product.variants.exists()
        proposed = []
        for formset in formsets:
            if formset.model is Variant:
                for row in formset.forms:
                    if row.instance.pk or row.has_changed():
                        values = list(row.cleaned_data.get("selected_values", ()))
                        ids = {value.attribute_id for value in values}
                        if not ids or len(ids) != len(values):
                            raise ValidationError(
                                gettext_lazy("Select exactly one value for each attribute.")
                            )
                        proposed.append(ids)
        if proposed:
            if any(ids != proposed[0] for ids in proposed):
                raise ValidationError(gettext_lazy("All variants must have the same attributes."))
            if existing and (product.kind != Product.Kind.VARIABLE or dimensions != proposed[0]):
                raise ValidationError(
                    gettext_lazy(
                        "To change an existing item type or dimensions, "
                        "use the product combination or type correction first."
                    )
                )
            if not existing:
                product.kind = Product.Kind.VARIABLE
                product.variation_attributes.set(proposed[0])
        elif not existing and product.kind != Product.Kind.VARIABLE:
            product.kind = Product.Kind.SIMPLE
            product.variation_attributes.clear()
        product.save(update_fields=["kind"])
        if (
            existing
            and product.kind == Product.Kind.SIMPLE
            and data["parent_code"]
            and normalized(data["parent_code"]).upper() != product.catalog_sku
            and not request.user.has_perm("catalog.change_variant")
        ):
            raise ValidationError(
                {"parent_code": gettext_lazy("You do not have permission to change the item code.")}
            )
        try:
            assign_parent_sku(product, data["parent_code"])
        except ValidationError as error:
            raise ValidationError({"parent_code": error.messages}) from error
        if product.kind == Product.Kind.VARIABLE:
            if any(
                data.get(field) is not None
                for field in ("simple_price", "simple_stock", "simple_threshold")
            ):
                raise ValidationError(gettext_lazy("Enter price and stock in the variant row."))
        elif data.get("simple_price") is None and any(
            data.get(field) is not None for field in ("simple_stock", "simple_threshold")
        ):
            raise ValidationError({"simple_price": gettext_lazy("Enter the base price.")})

        if (
            product.kind == Product.Kind.SIMPLE
            and data.get("simple_price") is not None
            and {"simple_price", "simple_stock", "simple_threshold"}.intersection(form.changed_data)
        ):
            variant = product.variants.first()
            permission = "change" if variant else "add"
            if not request.user.has_perm(f"catalog.{permission}_variant"):
                raise ValidationError(
                    gettext_lazy("You do not have permission to change the sellable item.")
                )
            variant = variant or Variant(product=product)
            variant.price = data["simple_price"]
            if data["simple_threshold"] is not None:
                variant.low_stock_threshold = data["simple_threshold"]
            save_commercial_item(variant, [], data, data["simple_stock"], request.user)
        for formset in formsets:
            self.save_formset(request, form, formset, change)
        set_status(product.pk, final_status)

    def get_inlines(self, request, obj):
        return (PriceInline, ImageInline, DiscountInline)

    def save_formset(self, request, form, formset, change):
        save_product_formset(formset, form.instance, request.user)


class RelatedAdmin(admin.ModelAdmin):
    def get_model_perms(self, request):
        return {}

    @transaction.atomic
    def changeform_view(self, request, object_id=None, form_url="", extra_context=None):
        if request.method == "POST":
            current = self.get_object(request, object_id) if object_id else None
            raw = str(current.product_id if current else request.POST.get("product", ""))
            if raw.isascii() and raw.isdecimal() and len(raw) <= 19:
                Product.objects.select_for_update().filter(pk=raw).first()
        return super().changeform_view(request, object_id, form_url, extra_context)

    def has_change_permission(self, request, obj=None):
        return super().has_change_permission(request, obj) and (
            obj is None or obj.product.status != Product.Status.ARCHIVED
        )


class VariantForm(AdjustmentForm):
    selected_values = forms.ModelMultipleChoiceField(
        label=gettext_lazy("Variant values"),
        queryset=AttributeValue.objects.select_related("attribute"),
        required=False,
    )
    quantity = forms.IntegerField(
        label=gettext_lazy("Final stock"),
        min_value=0,
        max_value=2147483647,
        required=False,
        help_text=gettext_lazy("Leave blank to preserve the current stock."),
    )

    class Meta:
        model = Variant
        exclude = ("values", "stock")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.initial["selected_values"] = self.instance.values.all()
            for field in ("product", "sku", "selected_values"):
                self.fields[field].disabled = True

    def clean_sku(self):
        return normalized(self.cleaned_data["sku"]).upper()

    def clean(self):
        data = super().clean()
        product, values = data.get("product"), data.get("selected_values")
        if not product or values is None:
            return data
        attributes = [value.attribute_id for value in values]
        configured = set(product.variation_attributes.values_list("pk", flat=True))
        if (
            len(attributes) != len(set(attributes))
            or set(attributes) != configured
            or (product.kind == Product.Kind.VARIABLE) != bool(attributes)
        ):
            self.add_error(
                "selected_values",
                gettext_lazy("Select one value for each product variant attribute."),
            )
        if not self.instance.pk:
            if (
                product.kind == Product.Kind.SIMPLE
                and product.reserved_sku
                and data.get("sku")
                and data["sku"] != product.reserved_sku
            ):
                self.add_error(
                    "sku", gettext_lazy("The simple item code must match the product code.")
                )
            if product.status != Product.Status.DRAFT:
                self.add_error("product", gettext_lazy("Items can only be added in draft status."))
            candidates = product.variants.prefetch_related("values")
            selected = {value.pk for value in values}
            if any({value.pk for value in item.values.all()} == selected for item in candidates):
                self.add_error(
                    "selected_values", gettext_lazy("The item combination is duplicated.")
                )
        elif product.status == Product.Status.PUBLISHED and not data.get("active"):
            if not product.variants.filter(active=True).exclude(pk=self.instance.pk).exists():
                self.add_error(
                    "active", gettext_lazy("A published product must have an active item.")
                )
        return data


class StockFilter(admin.SimpleListFilter):
    title = gettext_lazy("Stock status")
    parameter_name = "stock_status"

    def lookups(self, request, model_admin):
        return tuple(LABELS.items())

    def queryset(self, request, queryset):
        if self.value() == "out":
            return queryset.filter(stock__lte=F("reserved_count"))
        if self.value() == "low":
            return queryset.filter(
                stock__gt=F("reserved_count"),
                stock__lte=F("low_stock_threshold") + F("reserved_count"),
            )
        if self.value() == "in":
            return queryset.filter(stock__gt=F("low_stock_threshold") + F("reserved_count"))
        return queryset


@admin.register(Variant)
class VariantAdmin(RelatedAdmin, ProtectedAdmin):
    form = VariantForm
    list_display = (
        "sku",
        "product",
        "price",
        "physical_units",
        "reserved_units",
        "available_units",
        "low_stock_threshold",
        "active",
        "status",
    )
    list_select_related = ("product",)
    list_filter = (StockFilter, "active", "product__primary_category")
    search_fields = ("sku", "product__title", "product__reserved_sku", "=product__id")
    autocomplete_fields = ("product",)
    readonly_fields = ("stock", "reserved_units", "available_units")

    def get_queryset(self, request):
        return with_reserved(super().get_queryset(request))

    @admin.display(description=gettext_lazy("Physical stock"), ordering="stock")
    def physical_units(self, variant):
        return variant.stock if variant and variant.pk else 0

    @admin.display(description=gettext_lazy("Active reservation"))
    def reserved_units(self, variant):
        return variant.reserved_count if variant and variant.pk else 0

    @admin.display(description=gettext_lazy("Purchasable stock"))
    def available_units(self, variant):
        return available(variant) if variant and variant.pk else 0

    @admin.display(description=gettext_lazy("Stock status"))
    def status(self, variant):
        return LABELS[stock_status(variant)]

    def save_model(self, request, obj, form, change):
        save_commercial_item(
            obj,
            form.cleaned_data["selected_values"],
            form.cleaned_data,
            form.cleaned_data["quantity"],
            request.user,
        )


class ImageForm(forms.ModelForm):
    file = forms.FileField(label=gettext_lazy("Image"))

    class Meta:
        model = ProductImage
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["product"].disabled = True
            if self.instance.product.status == Product.Status.PUBLISHED and self.instance.cover:
                self.fields["cover"].disabled = self.fields["variant"].disabled = True

    def clean_file(self):
        file = self.cleaned_data["file"]
        if "file" in self.changed_data:
            try:
                return optimized_image(file)
            finally:
                file.seek(0)
        return file

    def clean(self):
        data = super().clean()
        if data.get("product") and data["product"].status == Product.Status.ARCHIVED:
            self.add_error("product", gettext_lazy("An archived product cannot be edited."))
        return data


@admin.register(ProductImage)
class ProductImageAdmin(BilingualFields, RelatedAdmin):
    form = ImageForm
    list_display = ("product", "variant", "alt", "cover", "position")
    list_select_related = ("product", "variant")
    list_filter = ("product", "cover")
    search_fields = ("product__title", "alt")
    autocomplete_fields = ("product", "variant")
    actions = None

    def has_delete_permission(self, request, obj=None):
        return super().has_delete_permission(request, obj) and (
            obj is None
            or (
                obj.product.status != Product.Status.ARCHIVED
                and (not obj.cover or obj.product.status != Product.Status.PUBLISHED)
            )
        )

    @transaction.atomic
    def delete_view(self, request, object_id, extra_context=None):
        image = self.get_object(request, object_id)
        if request.method == "POST" and image:
            Product.objects.select_for_update().get(pk=image.product_id)
        return super().delete_view(request, object_id, extra_context)


class DiscountForm(forms.ModelForm):
    class Meta:
        model = Discount
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["product"].disabled = True

    def clean(self):
        data = super().clean()
        product, variants = data.get("product"), data.get("variants")
        if not product or variants is None:
            return data
        if product.status == Product.Status.ARCHIVED:
            self.add_error("product", gettext_lazy("An archived product cannot be edited."))
        if variants.exclude(product=product).exists():
            self.add_error("variants", gettext_lazy("All items must belong to this product."))
        targets = variants if variants.exists() else product.variants.all()
        value = data.get("value")
        if value and data.get("kind") == Discount.Kind.FIXED:
            if targets.filter(price__lte=value).exists():
                self.add_error("value", gettext_lazy("The discount must be below the item price."))
        return data


@admin.register(Discount)
class DiscountAdmin(RelatedAdmin, ProtectedAdmin):
    form = DiscountForm
    list_display = ("product", "kind", "value", "active", "starts_at", "ends_at", "current")
    list_select_related = ("product",)
    list_filter = ("kind", "active", "product")
    search_fields = ("product__title",)
    autocomplete_fields = ("product", "variants")

    @admin.display(description=gettext_lazy("Within active period"), boolean=True)
    def current(self, discount):
        now = timezone.now()
        return (
            discount.active
            and (not discount.starts_at or discount.starts_at <= now)
            and (not discount.ends_at or now < discount.ends_at)
        )


class InlineVariantForm(AdjustmentForm):
    selected_values = forms.ModelMultipleChoiceField(
        label=gettext_lazy("Attribute values"),
        queryset=AttributeValue.objects.select_related("attribute"),
        required=False,
    )
    quantity = forms.IntegerField(
        label=gettext_lazy("Final stock"),
        min_value=0,
        max_value=2147483647,
        required=False,
        help_text=gettext_lazy("Leave blank to keep stock unchanged."),
    )

    class Meta:
        model = Variant
        fields = ("sku", "price", "low_stock_threshold")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["selected_values"].widget = AttributeSelectMultiple(
            choices=self.fields["selected_values"].choices
        )
        if self.instance.pk:
            self.initial["selected_values"] = self.instance.values.all()
            self.fields["sku"].disabled = self.fields["selected_values"].disabled = True
            self.fields["quantity"].help_text = gettext("Current stock: %(stock)s") % {
                "stock": self.instance.stock
            }

    def clean(self):
        data = super().clean()
        if self.instance.pk and self.add_prefix("selected_values") in self.data:
            submitted = set(self.data.getlist(self.add_prefix("selected_values")))
            expected = {str(value.pk) for value in self.instance.values.all()}
            if submitted != expected:
                self.add_error(
                    "selected_values",
                    gettext_lazy("The existing item combination cannot be changed."),
                )
        return data

    def _get_validation_exclusions(self):
        # The allocator validates submitted SKU values and supports multiple blank rows.
        return super()._get_validation_exclusions() | {"sku"}

    def clean_sku(self):
        return normalized(self.cleaned_data["sku"]).upper()


class AttributeSelectMultiple(forms.SelectMultiple):
    def create_option(self, name, value, *args, **kwargs):
        option = super().create_option(name, value, *args, **kwargs)
        if hasattr(value, "instance"):
            option["attrs"]["data-attribute"] = value.instance.attribute_id
        return option


class PriceInline(admin.StackedInline):
    model = Variant
    form = InlineVariantForm
    fields = (
        "selected_values",
        "sku",
        "price",
        "quantity",
        "adjustment_reason",
        "confirm_price",
        "low_stock_threshold",
        "current_price",
    )
    readonly_fields = ("current_price",)
    verbose_name = gettext_lazy("Product variant")
    verbose_name_plural = gettext_lazy("Attributes and variants")
    can_delete = False
    extra = 0

    def get_extra(self, request, obj=None, **kwargs):
        return 1 if request.GET.get("add_variant") == "1" else 0

    def get_queryset(self, request):
        return super().get_queryset(request).filter(product__kind=Product.Kind.VARIABLE)

    @admin.display(description=gettext_lazy("Current price"))
    def current_price(self, variant):
        return show_price(effective_price(variant)) if variant.pk else "—"


class InlineImageForm(ImageForm):
    def __init__(self, *args, **kwargs):
        forms.ModelForm.__init__(self, *args, **kwargs)
        self.fields["cover"].label = gettext_lazy("Primary image")
        self.fields["cover"].help_text = gettext_lazy(
            "If there is no primary image, the first new shared image will be selected."
        )
        self.fields["file"].help_text = gettext_lazy(
            "Select the new file again after a form error."
        )

    confirm_remove = forms.BooleanField(
        label=gettext_lazy("I confirm image deletion"), required=False
    )

    def _get_validation_exclusions(self):
        # The final formset validates the shared cover after removals and replacements.
        return super()._get_validation_exclusions() | {"cover"}


class ProductScopedFormSet(forms.BaseInlineFormSet):
    def add_fields(self, form, index):
        super().add_fields(form, index)
        for name in ("variant", "variants"):
            if name in form.fields:
                form.fields[name].queryset = (
                    self.instance.variants.all() if self.instance.pk else Variant.objects.none()
                )

    def clean(self):
        for form in self.forms:
            if (
                getattr(form, "cleaned_data", {}).get("DELETE")
                and "confirm_remove" in form.fields
                and not form.cleaned_data.get("confirm_remove")
            ):
                raise ValidationError(gettext_lazy("Confirm image deletion."))
        super().clean()


class ImageInline(BilingualFields, admin.StackedInline):
    model = ProductImage
    form = InlineImageForm
    formset = ProductScopedFormSet
    extra = 0
    verbose_name = gettext_lazy("Image")
    verbose_name_plural = gettext_lazy("Product gallery images")

    def get_extra(self, request, obj=None, **kwargs):
        return 1 if request.GET.get("add_image") == "1" else 0

    fields = ("preview", "file", "alt", "alt_en", "cover", "position", "variant", "confirm_remove")
    readonly_fields = ("preview",)

    @admin.display(description=gettext_lazy("Image preview and role"))
    def preview(self, image):
        if image and image.file:
            return format_html(
                '<img class="catalog-thumb" src="{}" alt="{}" width="72"> <span>{}</span>',
                image.file.url,
                image.alt,
                gettext_lazy("Primary image") if image.cover else gettext_lazy("Gallery image"),
            )
        return "—"


class DiscountInline(admin.StackedInline):
    model = Discount
    formset = ProductScopedFormSet
    extra = 0
    can_delete = False
    verbose_name = gettext_lazy("Discount")
    verbose_name_plural = gettext_lazy("Discounts")

    def get_extra(self, request, obj=None, **kwargs):
        return 1 if request.GET.get("add_discount") == "1" else 0

    fields = ("kind", "value", "active", "starts_at", "ends_at", "scope")
    readonly_fields = ("scope",)

    @admin.display(description=gettext_lazy("Discount scope"))
    def scope(self, discount):
        if discount and discount.pk and discount.variants.exists():
            return gettext_lazy("Discount limited to previous items")
        return gettext_lazy("All product items")


def save_product_formset(formset, product, actor):
    instances = formset.save(commit=False)
    if formset.model is Variant:
        if product.kind != Product.Kind.VARIABLE and instances:
            raise ValidationError(
                gettext_lazy("Enter the simple product item in the pricing section.")
            )
        edits = {row.instance.pk: row for row in formset.forms if row.instance.pk}
        new_rows = iter(row for row in formset.extra_forms if row.has_changed())
        for variant in instances:
            row = edits[variant.pk] if variant.pk else next(new_rows)
            if not variant.pk:
                last = (
                    product.variants.order_by("-position")
                    .values_list("position", flat=True)
                    .first()
                )
                variant.position = 0 if last is None else last + 1
            save_commercial_item(
                variant,
                row.cleaned_data["selected_values"],
                row.cleaned_data,
                row.cleaned_data["quantity"],
                actor,
            )
        return
    for instance in formset.deleted_objects:
        instance.delete()
    if formset.model is ProductImage:
        changing = [image.pk for image in instances if image.pk]
        if (
            not product.images.filter(cover=True).exists()
            and not formset.deleted_objects
            and not any(image.cover for image in instances)
        ):
            shared = next(
                (
                    image
                    for image in instances
                    if not image.pk and not image.variant_id and image.file
                ),
                None,
            )
            if shared:
                shared.cover = True
        covers = ProductImage.objects.filter(product=product, cover=True)
        if covers.exclude(pk__in=changing).count() + sum(image.cover for image in instances) > 1:
            raise ValidationError(gettext_lazy("Select only one primary image."))
        covers.filter(pk__in=changing).update(cover=False)
        for image in instances:
            image.clean()
    for instance in instances:
        instance.save()
    formset.save_m2m()
    if formset.model is Discount:
        for discount in instances:
            targets = discount.variants.all()
            if not targets.exists():
                targets = product.variants.all()
            if (
                discount.kind == Discount.Kind.FIXED
                and targets.filter(price__lte=discount.value).exists()
            ):
                raise ValidationError(
                    gettext_lazy(
                        "The fixed discount must be below the price of every eligible item."
                    )
                )


class ReconfigureForm(forms.Form):
    variant = forms.ModelChoiceField(
        label=gettext_lazy("Sellable item"), queryset=Variant.objects.none()
    )
    values = forms.ModelMultipleChoiceField(
        label=gettext_lazy("New combination (leave blank for a simple product)"),
        queryset=AttributeValue.objects.select_related("attribute"),
        required=False,
    )
    confirm = forms.BooleanField(
        label=gettext_lazy("I confirm the combination or type change and its consequences")
    )

    def __init__(self, *args, product, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["variant"].queryset = product.variants.all()


@admin.register(DepartmentPresentation)
class DepartmentAdmin(BilingualFields, ProtectedAdmin):
    list_display = ("title", "key", "root", "position", "active", "homepage", "navigation")
    list_select_related = ("root",)
    list_filter = ("active", "homepage", "navigation")
    search_fields = ("title", "title_en", "key")

    def get_readonly_fields(self, request, obj=None):
        return ("key",) if obj else ()


@admin.register(CommercialChange)
class CommercialChangeAdmin(ProtectedAdmin):
    list_display = (
        "sku",
        "kind",
        "before",
        "delta",
        "after",
        "reason",
        "actor_id",
        "order_id",
        "created_at",
    )
    list_filter = ("kind", "created_at")
    search_fields = ("sku", "=variant_id", "=product_id", "=order_id", "operation")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
