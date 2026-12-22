import unicodedata
from pathlib import PurePath
from uuid import uuid4

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.db.models import F, Q
from django.utils.translation import get_language
from django.utils.translation import gettext_lazy as _

TEXT_MAP = str.maketrans("يك٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "یک01234567890123456789")


def normalized(value):
    return " ".join(unicodedata.normalize("NFKC", value).translate(TEXT_MAP).casefold().split())


def localized_content(instance, field):
    if get_language() == "en":
        return getattr(instance, field + "_en") or getattr(instance, field)
    return getattr(instance, field)


def image_path(instance, filename):
    namespace = "demo" if instance.product.demo_key else "uploads"
    return f"catalog/{namespace}/{uuid4().hex}{PurePath(filename).suffix.lower()}"


class Timestamped(models.Model):
    created_at = models.DateTimeField(_("Time created"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Time edited"), auto_now=True)

    class Meta:
        abstract = True


class Category(Timestamped):
    name = models.CharField(_("Name"), max_length=120)
    name_en = models.CharField(_("English name"), max_length=120, blank=True)
    slug = models.SlugField(_("Slug"), unique=True, allow_unicode=True)
    parent = models.ForeignKey(
        "self",
        models.PROTECT,
        null=True,
        blank=True,
        related_name="children",
        verbose_name=_("Parent"),
    )
    description = models.TextField(_("Description"), blank=True)
    description_en = models.TextField(_("English description"), blank=True)
    active = models.BooleanField(_("Active"), default=True)
    position = models.PositiveIntegerField(_("Order position"), default=0)
    seo_title = models.CharField(_("SEO title"), max_length=160, blank=True)
    seo_title_en = models.CharField(_("English SEO title"), max_length=160, blank=True)
    seo_description = models.CharField(_("SEO description"), max_length=320, blank=True)
    seo_description_en = models.CharField(_("English SEO description"), max_length=320, blank=True)

    class Meta:
        ordering = ["position", "pk"]
        verbose_name = _("Catalog category")
        verbose_name_plural = _("Categories")
        constraints = [
            models.CheckConstraint(condition=~Q(parent=F("pk")), name="catalog_no_self_parent")
        ]

    @property
    def display_name(self):
        return localized_content(self, "name")

    @property
    def display_description(self):
        return localized_content(self, "description")

    @property
    def display_seo_title(self):
        return localized_content(self, "seo_title")

    @property
    def display_seo_description(self):
        return localized_content(self, "seo_description")

    def __str__(self):
        return self.name

    def clean(self):
        seen = {self.pk}
        category = self.parent
        while category:
            if category.pk in seen:
                raise ValidationError(
                    {"parent": _("Selecting this parent category would create a cycle.")}
                )
            seen.add(category.pk)
            category = category.parent

    def hierarchy_active(self):
        seen = set()
        category = self
        while category:
            if not category.active or category.pk in seen:
                return False
            seen.add(category.pk)
            category = category.parent
        return True


class Attribute(models.Model):
    name = models.CharField(_("Attribute name"), max_length=100)
    name_en = models.CharField(_("English attribute name"), max_length=100, blank=True)
    key = models.CharField(_("Normalized key"), max_length=200, unique=True, editable=False)

    class Meta:
        verbose_name = _("Attribute")
        verbose_name_plural = _("Attributes")

    @property
    def display_name(self):
        return localized_content(self, "name")

    def __str__(self):
        return self.name

    def clean(self):
        key = normalized(self.name)
        if not key or Attribute.objects.filter(key=key).exclude(pk=self.pk).exists():
            raise ValidationError({"name": _("Enter a valid unique attribute name.")})

    def save(self, *args, **kwargs):
        self.key = normalized(self.name)
        super().save(*args, **kwargs)


class AttributeValue(models.Model):
    attribute = models.ForeignKey(Attribute, models.PROTECT, verbose_name=_("Attribute"))
    name = models.CharField(_("Value"), max_length=100)
    name_en = models.CharField(_("English value"), max_length=100, blank=True)
    key = models.CharField(_("Normalized key"), max_length=200, editable=False)

    class Meta:
        verbose_name = _("Attribute value")
        verbose_name_plural = _("Attribute values")
        constraints = [
            models.UniqueConstraint(fields=["attribute", "key"], name="catalog_unique_value")
        ]

    @property
    def display_name(self):
        return localized_content(self, "name")

    @property
    def display_label(self):
        return f"{self.attribute.display_name} · {self.display_name}"

    def __str__(self):
        return f"{self.attribute} · {self.name}"

    def clean(self):
        if (
            self.pk
            and AttributeValue.objects.filter(pk=self.pk)
            .exclude(attribute_id=self.attribute_id)
            .exists()
        ):
            raise ValidationError(
                {"attribute": _("The attribute of an existing value cannot be changed.")}
            )
        key = normalized(self.name)
        if (
            not key
            or AttributeValue.objects.filter(attribute_id=self.attribute_id, key=key)
            .exclude(pk=self.pk)
            .exists()
        ):
            raise ValidationError({"name": _("Enter a valid unique value.")})

    def save(self, *args, **kwargs):
        self.key = normalized(self.name)
        super().save(*args, **kwargs)


class Product(Timestamped):
    class Kind(models.TextChoices):
        SIMPLE = "simple", _("Simple")
        VARIABLE = "variable", _("Variable")

    class Status(models.TextChoices):
        DRAFT = "draft", _("Draft")
        PUBLISHED = "published", _("Published product status")
        ARCHIVED = "archived", _("Archived")

    title = models.CharField(_("Product name"), max_length=180)
    title_en = models.CharField(_("English product name"), max_length=180, blank=True)
    slug = models.SlugField(_("Slug"), unique=True, allow_unicode=True)
    kind = models.CharField(_("Type"), max_length=10, choices=Kind, default=Kind.SIMPLE)
    primary_category = models.ForeignKey(
        Category, models.PROTECT, verbose_name=_("Primary category")
    )
    categories = models.ManyToManyField(
        Category,
        through="AdditionalCategory",
        related_name="additional_products",
        verbose_name=_("Additional categories"),
    )
    variation_attributes = models.ManyToManyField(
        Attribute, through="VariationAttribute", verbose_name=_("Variant attributes")
    )
    reserved_sku = models.CharField(
        _("Product code"), max_length=64, unique=True, null=True, blank=True, editable=False
    )
    selling_enabled = models.BooleanField(_("Enabled for selling"), default=True)
    PREVIEW_KEY_PREFIX = "awim-preview-"

    @property
    def development_preview(self):
        return bool(self.demo_key and self.demo_key.startswith(self.PREVIEW_KEY_PREFIX))

    def clean(self):
        super().clean()
        if self.development_preview and self.selling_enabled:
            raise ValidationError(
                {"selling_enabled": _("Development preview products cannot be sold.")}
            )

    @property
    def catalog_sku(self):
        if self.reserved_sku:
            return self.reserved_sku
        if self.kind == self.Kind.SIMPLE and self.pk:
            return next((variant.sku for variant in self.variants.all()), "")
        return ""

    summary = models.CharField(_("Short description"), max_length=320, blank=True)
    summary_en = models.CharField(_("English short description"), max_length=320, blank=True)
    description = models.TextField(_("Description"), blank=True)
    description_en = models.TextField(_("English description"), blank=True)
    status = models.CharField(_("Status"), max_length=10, choices=Status, default=Status.DRAFT)
    featured = models.BooleanField(_("Featured"), default=False)
    seo_title = models.CharField(_("SEO title"), max_length=160, blank=True)
    seo_title_en = models.CharField(_("English SEO title"), max_length=160, blank=True)
    seo_description = models.CharField(_("SEO description"), max_length=320, blank=True)
    seo_description_en = models.CharField(_("English SEO description"), max_length=320, blank=True)
    published_at = models.DateTimeField(_("Publication time"), null=True, blank=True)
    demo_key = models.CharField(
        _("Display identifier"), max_length=40, unique=True, null=True, blank=True
    )

    class Meta:
        verbose_name = _("Product")
        verbose_name_plural = _("Products")
        permissions = [("restore_archived_product", _("Can restore archived products to draft"))]
        indexes = [models.Index(fields=["status", "-published_at", "id"])]

    @property
    def display_title(self):
        return localized_content(self, "title")

    @property
    def display_summary(self):
        return localized_content(self, "summary")

    @property
    def display_description(self):
        return localized_content(self, "description")

    @property
    def display_seo_title(self):
        return localized_content(self, "seo_title")

    @property
    def display_seo_description(self):
        return localized_content(self, "seo_description")

    def __str__(self):
        return self.title


class AdditionalCategory(models.Model):
    product = models.ForeignKey(Product, models.CASCADE, verbose_name=_("Product"))
    category = models.ForeignKey(Category, models.PROTECT, verbose_name=_("Catalog category"))

    class Meta:
        verbose_name = _("Additional category")
        verbose_name_plural = _("Additional categories")
        constraints = [
            models.UniqueConstraint(fields=["product", "category"], name="catalog_extra_category")
        ]

    def clean(self):
        if self.product_id and self.category_id == self.product.primary_category_id:
            raise ValidationError({"category": _("Do not select the primary category again.")})


class VariationAttribute(models.Model):
    product = models.ForeignKey(Product, models.CASCADE, verbose_name=_("Product"))
    attribute = models.ForeignKey(Attribute, models.PROTECT, verbose_name=_("Attribute"))

    class Meta:
        verbose_name = _("Variant attribute")
        verbose_name_plural = _("Variant attributes")
        constraints = [
            models.UniqueConstraint(fields=["product", "attribute"], name="catalog_variation_attr")
        ]


class Specification(models.Model):
    product = models.ForeignKey(Product, models.CASCADE, verbose_name=_("Product"))
    value = models.ForeignKey(AttributeValue, models.PROTECT, verbose_name=_("Value"))

    class Meta:
        verbose_name = _("Specification")
        verbose_name_plural = _("Specifications")
        constraints = [
            models.UniqueConstraint(
                fields=["product", "value"], name="catalog_unique_specification"
            )
        ]


class Variant(Timestamped):
    product = models.ForeignKey(
        Product, models.PROTECT, related_name="variants", verbose_name=_("Product")
    )
    sku = models.CharField(
        _("Item identifier"),
        max_length=64,
        unique=True,
        blank=True,
        validators=[
            RegexValidator(r"\A[A-Z0-9][A-Z0-9-]*\Z", _("The item identifier is invalid."))
        ],
    )
    signature = models.CharField(_("Combination"), max_length=64, editable=False, default="")
    values = models.ManyToManyField(
        AttributeValue, through="VariantValue", verbose_name=_("Variant values")
    )
    price = models.PositiveBigIntegerField(_("Price (Toman)"), validators=[MinValueValidator(1)])
    stock = models.PositiveIntegerField(_("Stock"), default=0)
    low_stock_threshold = models.PositiveIntegerField(_("Low stock threshold"), default=0)
    active = models.BooleanField(_("Active"), default=True)
    position = models.PositiveIntegerField(_("Order position"), default=0)

    class Meta:
        ordering = ["position", "pk"]
        verbose_name = _("Sellable item")
        verbose_name_plural = _("Sellable items")
        constraints = [
            models.UniqueConstraint(fields=["product", "signature"], name="catalog_variant_combo"),
            models.CheckConstraint(condition=Q(price__gt=0), name="catalog_positive_price"),
        ]

    def __str__(self):
        return self.sku


class VariantValue(models.Model):
    variant = models.ForeignKey(Variant, models.CASCADE, verbose_name=_("Item"))
    value = models.ForeignKey(AttributeValue, models.PROTECT, verbose_name=_("Value"))

    class Meta:
        verbose_name = _("Variant value")
        verbose_name_plural = _("Variant values")
        constraints = [
            models.UniqueConstraint(fields=["variant", "value"], name="catalog_variant_value")
        ]


class ProductImage(Timestamped):
    product = models.ForeignKey(
        Product, models.CASCADE, related_name="images", verbose_name=_("Product")
    )
    variant = models.ForeignKey(
        Variant, models.PROTECT, null=True, blank=True, verbose_name=_("Item")
    )
    file = models.ImageField(_("Image"), upload_to=image_path, max_length=180)
    alt_en = models.CharField(_("English alternative text"), max_length=180, blank=True)

    @property
    def display_alt(self):
        return localized_content(self, "alt")

    alt = models.CharField(_("Alternative text"), max_length=180)
    cover = models.BooleanField(_("Primary image"), default=False)
    position = models.PositiveIntegerField(_("Order position"), default=0)

    class Meta:
        ordering = ["position", "pk"]
        verbose_name = _("Product image")
        verbose_name_plural = _("Product images")
        constraints = [
            models.UniqueConstraint(
                fields=["product"], condition=Q(cover=True), name="catalog_single_cover"
            ),
            models.CheckConstraint(
                condition=Q(cover=False) | Q(variant__isnull=True), name="catalog_cover_shared"
            ),
        ]

    def __str__(self):
        return self.alt

    def clean(self):
        if self.variant_id and self.variant.product_id != self.product_id:
            raise ValidationError({"variant": _("The item must belong to this product.")})
        if self.cover and self.variant_id:
            raise ValidationError({"cover": _("The primary image must be shared.")})


class Discount(Timestamped):
    class Kind(models.TextChoices):
        PERCENT = "percent", _("Percentage")
        FIXED = "fixed", _("Fixed amount")

    product = models.ForeignKey(
        Product, models.PROTECT, related_name="discounts", verbose_name=_("Product")
    )
    variants = models.ManyToManyField(Variant, blank=True, verbose_name=_("Eligible items"))
    kind = models.CharField(_("Discount type"), max_length=8, choices=Kind)
    value = models.PositiveBigIntegerField(_("Value"), validators=[MinValueValidator(1)])
    active = models.BooleanField(_("Active"), default=True)
    starts_at = models.DateTimeField(_("Start"), null=True, blank=True)
    ends_at = models.DateTimeField(_("End"), null=True, blank=True)

    class Meta:
        verbose_name = _("Discount")
        verbose_name_plural = _("Discounts")
        constraints = [
            models.CheckConstraint(
                condition=Q(value__gt=0) & (Q(kind="fixed") | Q(kind="percent", value__lt=100)),
                name="catalog_discount_value",
            ),
            models.CheckConstraint(
                condition=Q(starts_at__isnull=True)
                | Q(ends_at__isnull=True)
                | Q(ends_at__gt=F("starts_at")),
                name="catalog_discount_interval",
            ),
        ]

    def __str__(self):
        return f"{self.product} · {self.get_kind_display()}"


class RetiredSKU(models.Model):
    code = models.CharField(_("Retired identifier"), max_length=64, primary_key=True)

    class Meta:
        verbose_name = _("Retired identifier")
        verbose_name_plural = _("Retired identifiers")


class DepartmentPresentation(models.Model):
    key = models.SlugField(_("Department key"), unique=True)
    root = models.OneToOneField(
        Category,
        verbose_name=_("Root category"),
        on_delete=models.PROTECT,
        limit_choices_to={"parent__isnull": True},
    )
    title = models.CharField(_("Persian title"), max_length=150)
    title_en = models.CharField(_("English title"), max_length=150, blank=True)
    caption = models.CharField(_("Persian caption"), max_length=240, blank=True)
    caption_en = models.CharField(_("English caption"), max_length=240, blank=True)
    active = models.BooleanField(_("Active"), default=False)
    homepage = models.BooleanField(_("Show on homepage"), default=True)
    navigation = models.BooleanField(_("Show in navigation"), default=True)
    position = models.PositiveIntegerField(_("Position"), default=100)
    artwork = models.ImageField(_("Department artwork"), upload_to="departments/", blank=True)
    style = models.CharField(
        _("Presentation style"),
        choices=[("cover", _("Still cover")), ("motion", _("Original motion"))],
        default="cover",
        max_length=10,
    )

    class Meta:
        verbose_name = _("Department presentation")
        verbose_name_plural = _("Department presentations")
        ordering = ("position", "key")

    def __str__(self):
        return self.title

    def clean(self):
        from .departments import DEPARTMENT_KEYS_BY_SLUG

        if self.key == "brand" or self.key != self.key.lower():
            raise ValidationError({"key": _("Choose a lowercase department key other than brand.")})
        if self.style == "motion" and self.key not in DEPARTMENT_KEYS_BY_SLUG.values():
            raise ValidationError(
                {"style": _("Original motion requires an existing animated department.")}
            )
        if self.root_id and (
            self.root.parent_id or DEPARTMENT_KEYS_BY_SLUG.get(self.root.slug, self.key) != self.key
        ):
            raise ValidationError({"root": _("Select a compatible root category.")})
        if self.artwork and not self.artwork._committed:
            from .images import optimized_image

            content = optimized_image(self.artwork)
            content.name = f"{uuid4().hex}.webp"
            self.artwork = content


class CommercialChange(models.Model):
    """Stable identity snapshots survive controlled SKU retirement and product deletion."""

    class Kind(models.TextChoices):
        INITIAL = "initial", _("Initial inventory")
        STOCK = "stock", _("Inventory correction")
        SALE = "sale", _("Paid order deduction")
        PRICE = "price", _("Regular price change")

    kind = models.CharField(_("Operation"), choices=Kind, max_length=12)
    variant_id = models.PositiveBigIntegerField(_("Item"), db_index=True)
    product_id = models.PositiveBigIntegerField(_("Product"), db_index=True)
    sku = models.CharField(_("Item identifier"), max_length=64, db_index=True)
    before = models.PositiveBigIntegerField(_("Previous value"))
    after = models.PositiveBigIntegerField(_("New value"))
    delta = models.BigIntegerField(_("Difference"))
    reason = models.CharField(_("Reason"), max_length=250)
    source = models.CharField(_("Operation source"), max_length=32)
    actor_id = models.PositiveBigIntegerField(_("Staff identifier"), null=True)
    order_id = models.PositiveBigIntegerField(_("Order"), null=True)
    operation = models.CharField(_("Operation identifier"), max_length=120, unique=True, null=True)
    created_at = models.DateTimeField(_("Time created"), auto_now_add=True, db_index=True)

    class Meta:
        verbose_name = _("Stock and price entry")
        verbose_name_plural = _("Stock and price history")
        ordering = ("-pk",)
        default_permissions = ("view",)
        constraints = [
            models.CheckConstraint(
                condition=Q(after=F("before") + F("delta")) & ~Q(delta=0) & ~Q(reason=""),
                name="valid_commercial_delta",
            )
        ]

    def __str__(self):
        return f"{self.sku} · {self.get_kind_display()}"
