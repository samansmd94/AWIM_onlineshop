import unicodedata
from pathlib import PurePath
from uuid import uuid4

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.db.models import F, Q

TEXT_MAP = str.maketrans("يك٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "یک01234567890123456789")


def normalized(value):
    return " ".join(unicodedata.normalize("NFKC", value).translate(TEXT_MAP).casefold().split())


def image_path(instance, filename):
    namespace = "demo" if instance.product.demo_key else "uploads"
    return f"catalog/{namespace}/{uuid4().hex}{PurePath(filename).suffix.lower()}"


class Timestamped(models.Model):
    created_at = models.DateTimeField("زمان ایجاد", auto_now_add=True)
    updated_at = models.DateTimeField("زمان ویرایش", auto_now=True)

    class Meta:
        abstract = True


class Category(Timestamped):
    name = models.CharField("نام", max_length=120)
    slug = models.SlugField("نامک", unique=True, allow_unicode=True)
    parent = models.ForeignKey(
        "self", models.PROTECT, null=True, blank=True, related_name="children", verbose_name="والد"
    )
    description = models.TextField("توضیحات", blank=True)
    active = models.BooleanField("فعال", default=True)
    position = models.PositiveIntegerField("ترتیب", default=0)
    seo_title = models.CharField("عنوان سئو", max_length=160, blank=True)
    seo_description = models.CharField("توضیحات سئو", max_length=320, blank=True)

    class Meta:
        ordering = ["position", "pk"]
        verbose_name = "دسته"
        verbose_name_plural = "دسته‌بندی‌ها"
        constraints = [
            models.CheckConstraint(condition=~Q(parent=F("pk")), name="catalog_no_self_parent")
        ]

    def __str__(self):
        return self.name

    def clean(self):
        seen = {self.pk}
        category = self.parent
        while category:
            if category.pk in seen:
                raise ValidationError({"parent": "انتخاب دستهٔ والد باعث ایجاد چرخه می‌شود."})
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
    name = models.CharField("نام ویژگی", max_length=100)
    key = models.CharField("کلید نرمال", max_length=200, unique=True, editable=False)

    class Meta:
        verbose_name = "ویژگی"
        verbose_name_plural = "ویژگی‌ها"

    def __str__(self):
        return self.name

    def clean(self):
        key = normalized(self.name)
        if not key or Attribute.objects.filter(key=key).exclude(pk=self.pk).exists():
            raise ValidationError({"name": "نام ویژگی معتبر و یکتا وارد کنید."})

    def save(self, *args, **kwargs):
        self.key = normalized(self.name)
        super().save(*args, **kwargs)


class AttributeValue(models.Model):
    attribute = models.ForeignKey(Attribute, models.PROTECT, verbose_name="ویژگی")
    name = models.CharField("مقدار", max_length=100)
    key = models.CharField("کلید نرمال", max_length=200, editable=False)

    class Meta:
        verbose_name = "مقدار ویژگی"
        verbose_name_plural = "مقادیر ویژگی‌ها"
        constraints = [
            models.UniqueConstraint(fields=["attribute", "key"], name="catalog_unique_value")
        ]

    def __str__(self):
        return f"{self.attribute} · {self.name}"

    def clean(self):
        if (
            self.pk
            and AttributeValue.objects.filter(pk=self.pk)
            .exclude(attribute_id=self.attribute_id)
            .exists()
        ):
            raise ValidationError({"attribute": "ویژگی یک مقدار موجود قابل تغییر نیست."})
        key = normalized(self.name)
        if (
            not key
            or AttributeValue.objects.filter(attribute_id=self.attribute_id, key=key)
            .exclude(pk=self.pk)
            .exists()
        ):
            raise ValidationError({"name": "مقدار معتبر و یکتا وارد کنید."})

    def save(self, *args, **kwargs):
        self.key = normalized(self.name)
        super().save(*args, **kwargs)


class Product(Timestamped):
    class Kind(models.TextChoices):
        SIMPLE = "simple", "ساده"
        VARIABLE = "variable", "متغیر"

    class Status(models.TextChoices):
        DRAFT = "draft", "پیش‌نویس"
        PUBLISHED = "published", "منتشرشده"
        ARCHIVED = "archived", "بایگانی‌شده"

    title = models.CharField("نام محصول", max_length=180)
    slug = models.SlugField("نامک", unique=True, allow_unicode=True)
    kind = models.CharField("نوع", max_length=10, choices=Kind, default=Kind.SIMPLE)
    primary_category = models.ForeignKey(Category, models.PROTECT, verbose_name="دستهٔ اصلی")
    categories = models.ManyToManyField(
        Category,
        through="AdditionalCategory",
        related_name="additional_products",
        verbose_name="دسته‌های تکمیلی",
    )
    variation_attributes = models.ManyToManyField(
        Attribute, through="VariationAttribute", verbose_name="ویژگی‌های تنوع"
    )
    reserved_sku = models.CharField(
        "کد محصول", max_length=64, unique=True, null=True, blank=True, editable=False
    )
    selling_enabled = models.BooleanField("فعال برای فروش", default=True)
    PREVIEW_KEY_PREFIX = "awim-preview-"

    @property
    def development_preview(self):
        return bool(self.demo_key and self.demo_key.startswith(self.PREVIEW_KEY_PREFIX))

    def clean(self):
        super().clean()
        if self.development_preview and self.selling_enabled:
            raise ValidationError({"selling_enabled": "فروش پیش‌نمایش توسعه مجاز نیست."})

    @property
    def catalog_sku(self):
        if self.reserved_sku:
            return self.reserved_sku
        if self.kind == self.Kind.SIMPLE and self.pk:
            return next((variant.sku for variant in self.variants.all()), "")
        return ""

    summary = models.CharField("توضیح کوتاه", max_length=320, blank=True)
    description = models.TextField("توضیحات", blank=True)
    status = models.CharField("وضعیت", max_length=10, choices=Status, default=Status.DRAFT)
    featured = models.BooleanField("ویژه", default=False)
    seo_title = models.CharField("عنوان سئو", max_length=160, blank=True)
    seo_description = models.CharField("توضیحات سئو", max_length=320, blank=True)
    published_at = models.DateTimeField("زمان انتشار", null=True, blank=True)
    demo_key = models.CharField("شناسهٔ نمایشی", max_length=40, unique=True, null=True, blank=True)

    class Meta:
        verbose_name = "محصول"
        verbose_name_plural = "محصولات"
        indexes = [models.Index(fields=["status", "-published_at", "id"])]

    def __str__(self):
        return self.title


class AdditionalCategory(models.Model):
    product = models.ForeignKey(Product, models.CASCADE, verbose_name="محصول")
    category = models.ForeignKey(Category, models.PROTECT, verbose_name="دسته")

    class Meta:
        verbose_name = "دستهٔ تکمیلی"
        verbose_name_plural = "دسته‌های تکمیلی"
        constraints = [
            models.UniqueConstraint(fields=["product", "category"], name="catalog_extra_category")
        ]

    def clean(self):
        if self.product_id and self.category_id == self.product.primary_category_id:
            raise ValidationError({"category": "دستهٔ اصلی را دوباره انتخاب نکنید."})


class VariationAttribute(models.Model):
    product = models.ForeignKey(Product, models.CASCADE, verbose_name="محصول")
    attribute = models.ForeignKey(Attribute, models.PROTECT, verbose_name="ویژگی")

    class Meta:
        verbose_name = "ویژگی تنوع"
        verbose_name_plural = "ویژگی‌های تنوع"
        constraints = [
            models.UniqueConstraint(fields=["product", "attribute"], name="catalog_variation_attr")
        ]


class Specification(models.Model):
    product = models.ForeignKey(Product, models.CASCADE, verbose_name="محصول")
    value = models.ForeignKey(AttributeValue, models.PROTECT, verbose_name="مقدار")

    class Meta:
        verbose_name = "مشخصه"
        verbose_name_plural = "مشخصات"
        constraints = [
            models.UniqueConstraint(
                fields=["product", "value"], name="catalog_unique_specification"
            )
        ]


class Variant(Timestamped):
    product = models.ForeignKey(
        Product, models.PROTECT, related_name="variants", verbose_name="محصول"
    )
    sku = models.CharField(
        "شناسهٔ کالا",
        max_length=64,
        unique=True,
        blank=True,
        validators=[RegexValidator(r"\A[A-Z0-9][A-Z0-9-]*\Z", "شناسهٔ کالا معتبر نیست.")],
    )
    signature = models.CharField("ترکیب", max_length=64, editable=False, default="")
    values = models.ManyToManyField(
        AttributeValue, through="VariantValue", verbose_name="مقادیر تنوع"
    )
    price = models.PositiveBigIntegerField("قیمت (تومان)", validators=[MinValueValidator(1)])
    stock = models.PositiveIntegerField("موجودی", default=0)
    low_stock_threshold = models.PositiveIntegerField("آستانهٔ کم‌موجودی", default=0)
    active = models.BooleanField("فعال", default=True)
    position = models.PositiveIntegerField("ترتیب", default=0)

    class Meta:
        ordering = ["position", "pk"]
        verbose_name = "کالای قابل فروش"
        verbose_name_plural = "کالاهای قابل فروش"
        constraints = [
            models.UniqueConstraint(fields=["product", "signature"], name="catalog_variant_combo"),
            models.CheckConstraint(condition=Q(price__gt=0), name="catalog_positive_price"),
        ]

    def __str__(self):
        return self.sku


class VariantValue(models.Model):
    variant = models.ForeignKey(Variant, models.CASCADE, verbose_name="کالا")
    value = models.ForeignKey(AttributeValue, models.PROTECT, verbose_name="مقدار")

    class Meta:
        verbose_name = "مقدار تنوع"
        verbose_name_plural = "مقادیر تنوع"
        constraints = [
            models.UniqueConstraint(fields=["variant", "value"], name="catalog_variant_value")
        ]


class ProductImage(Timestamped):
    product = models.ForeignKey(
        Product, models.CASCADE, related_name="images", verbose_name="محصول"
    )
    variant = models.ForeignKey(Variant, models.PROTECT, null=True, blank=True, verbose_name="کالا")
    file = models.ImageField("تصویر", upload_to=image_path, max_length=180)
    alt = models.CharField("متن جایگزین", max_length=180)
    cover = models.BooleanField("تصویر اصلی", default=False)
    position = models.PositiveIntegerField("ترتیب", default=0)

    class Meta:
        ordering = ["position", "pk"]
        verbose_name = "تصویر محصول"
        verbose_name_plural = "تصاویر محصولات"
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
            raise ValidationError({"variant": "کالا باید متعلق به همین محصول باشد."})
        if self.cover and self.variant_id:
            raise ValidationError({"cover": "تصویر اصلی باید مشترک باشد."})


class Discount(Timestamped):
    class Kind(models.TextChoices):
        PERCENT = "percent", "درصدی"
        FIXED = "fixed", "مبلغ ثابت"

    product = models.ForeignKey(
        Product, models.PROTECT, related_name="discounts", verbose_name="محصول"
    )
    variants = models.ManyToManyField(Variant, blank=True, verbose_name="کالاهای مشمول")
    kind = models.CharField("نوع تخفیف", max_length=8, choices=Kind)
    value = models.PositiveBigIntegerField("مقدار", validators=[MinValueValidator(1)])
    active = models.BooleanField("فعال", default=True)
    starts_at = models.DateTimeField("شروع", null=True, blank=True)
    ends_at = models.DateTimeField("پایان", null=True, blank=True)

    class Meta:
        verbose_name = "تخفیف"
        verbose_name_plural = "تخفیف‌ها"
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
    code = models.CharField("شناسهٔ بازنشسته", max_length=64, primary_key=True)

    class Meta:
        verbose_name = "شناسهٔ بازنشسته"
        verbose_name_plural = "شناسه‌های بازنشسته"
