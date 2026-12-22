"""Isolated local rehearsal only. Excluded from the app image."""

import os
from io import BytesIO
from uuid import UUID

from django.conf import settings
from django.core.files.base import ContentFile
from django.db import connection, transaction
from django.test import override_settings
from django.utils import timezone
from PIL import Image

from apps.accounts.models import Address, User
from apps.cart.models import Cart, CartItem
from apps.catalog.models import Attribute, AttributeValue, Category, Product, ProductImage, Variant
from apps.catalog.services import save_variant, set_status
from apps.orders.models import OperationalEvent, Order
from apps.orders.services import create_order, digest, review
from apps.payments.models import MockReceipt
from apps.payments.services import initiate, verify
from apps.shipping.models import City, Province, ProvinceRate


@transaction.atomic
def seed():
    if (
        os.getenv("AWIM_FIXTURE") != "isolated"
        or settings.ALLOWED_HOSTS != ["localhost"]
        or settings.PAYMENT_MODE != "disabled"
        or settings.SMS_MODE != "disabled"
        or settings.DEBUG
        or connection.settings_dict["HOST"] != "db"
        or str(settings.MEDIA_ROOT) != "/app/media"
    ):
        raise RuntimeError("Only an isolated rehearsal is eligible")
    with connection.cursor() as cursor:
        cursor.execute("SELECT current_database(), current_user, pg_advisory_xact_lock(737041)")
        if cursor.fetchone()[:2] != ("awim", "awim_runtime"):
            raise RuntimeError("Wrong deployment")
    if (
        Category.objects.count() != 43
        or Category.objects.exclude(slug__startswith="awim-").exists()
        or any(model.objects.exists() for model in (Product, Order, User, Province))
    ):
        raise RuntimeError("Requires empty verification storage")
    category = Category.objects.create(name="آزمایش", slug="verification")
    attribute = Attribute.objects.create(name="رنگ")
    option = AttributeValue.objects.create(attribute=attribute, name="آبی")
    variants = []
    for kind in ("simple", "variable"):
        product = Product.objects.create(
            primary_category=category,
            slug="verification-" + kind,
            kind=kind,
            title="آزمایش " + kind,
            title_en="Verification " + kind,
        )
        values = []
        if kind == "variable":
            product.variation_attributes.add(attribute)
            values = [option]
        variants.append(save_variant(Variant(product=product, price=18000, stock=5), values))
        image = BytesIO()
        Image.new("RGB", (640, 640), "#247aaa").save(image, "WEBP")
        ProductImage.objects.create(
            product=product,
            cover=True,
            alt="آزمایش",
            file=ContentFile(image.getvalue(), name=kind + ".webp"),
        )
        set_status(product.pk, "published")
    province = Province.objects.create(name="آزمایش")
    city = City.objects.create(province=province, name="آزمایش")
    ProvinceRate.objects.create(province=province, fee=2000)
    user = User.objects.create_user(
        "09" + "0" * 9, mobile_verified_at=timezone.now(), first_name="آزمایش", last_name="آزمایش"
    )
    address = Address.objects.create(
        owner=user,
        recipient="آزمایش",
        mobile=user.mobile,
        city=city,
        postal_code="0123456789",
        street="خیابان آزمایشی",
    )
    cart = Cart.objects.create(customer=user)
    with override_settings(PAYMENT_MODE="mock", PAYMENT_ALLOW_MOCK=True):
        for index, variant in enumerate(variants, start=1):
            CartItem.objects.create(cart=cart, variant=variant, quantity=1)
            order = create_order(
                user, address.pk, UUID(int=index), digest(review(user, address.pk))
            )
            attempt = initiate(order.pk, user)
            if index == 1:
                MockReceipt.objects.create(attempt=attempt, outcome="success")
                if verify(attempt).state != "verified":
                    raise RuntimeError("Simulated verification failed")
    if not OperationalEvent.objects.filter(kind="simulated").exists():
        raise RuntimeError("Missing notification")
    print("Isolated fixtures ready", list(Order.objects.values_list("payment", flat=True)))


seed()
