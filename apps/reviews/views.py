from django.contrib import messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db.models import Exists, OuterRef, Prefetch, Subquery
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _
from django.views.decorators.http import require_http_methods, require_safe

from apps.accounts.views import customer_required
from apps.catalog.models import Product
from apps.catalog.services import display_image

from .forms import ReviewForm
from .models import Review, ReviewRevision
from .services import (
    eligible_items,
    evidence_for,
    historical_variation,
    overview,
    public_reviews,
    purchase_items,
    submit,
    withdraw,
)


def public_context(request, product):
    qs = (
        public_reviews(product)
        .select_related("published", "evidence__order")
        .prefetch_related("published__replies")
        .order_by("-published__approved_at", "-pk")
    )
    rating = request.GET.get("rating")
    if rating not in {"1", "2", "3", "4", "5"}:
        rating = ""
    if rating in {"1", "2", "3", "4", "5"}:
        qs = qs.filter(published__rating=int(rating))
    page = Paginator(qs, 10).get_page(request.GET.get("review_page"))
    for review in page:
        snapshot = review.evidence.order.customer_snapshot
        surname = snapshot.get("last_name", "").strip()
        review.public_name = (snapshot.get("first_name", "").strip() or _("Buyer")) + (
            " " + surname[0] + "." if surname else ""
        )
        review.variation = historical_variation(review.evidence.snapshot)
        review.reply = next(iter(review.published.replies.all()), None)
    own = (
        Review.objects.filter(customer_id=request.user.pk, product=product).first()
        if request.user.is_authenticated
        else None
    )
    return {
        "review_stats": overview(product),
        "review_page": page,
        "review_filter": rating,
        "own_review": own,
        "can_review": bool(request.user.is_authenticated and evidence_for(request.user, product)),
    }


@customer_required
@require_http_methods(["GET", "POST"])
def form(request, product_id):
    customer = request.customer_identity
    product = get_object_or_404(
        Product.objects.prefetch_related("images"), pk=product_id, status=Product.Status.PUBLISHED
    )
    evidence = evidence_for(customer, product)
    if not evidence:
        raise PermissionDenied
    own = Review.objects.filter(customer=customer, product=product).first()
    edit = bool(own and not own.withdrawn_at)
    latest = own.revisions.first() if edit else None
    initial = (
        {"rating": latest.rating, "title": latest.title, "body": latest.body} if latest else {}
    )
    form = ReviewForm(request.POST if request.method == "POST" else None, initial=initial)
    if request.method == "POST" and form.is_valid():
        try:
            submit(
                customer, product, **form.cleaned_data, edit=request.POST.get("intent") == "edit"
            )
        except ValidationError as exc:
            form.add_error(None, exc)
        else:
            messages.success(request, _("Your review was submitted for moderation."))
            return redirect("reviews:history")
    return render(
        request,
        "reviews/form.html",
        {
            "form": form,
            "product": product,
            "image": display_image(product),
            "edit": edit,
            "variation": historical_variation(evidence.snapshot),
        },
    )


@customer_required
@require_safe
def history(request):
    customer = request.customer_identity
    own = (
        Review.objects.filter(customer=customer)
        .select_related("product", "published", "evidence")
        .prefetch_related(
            "product__images",
            Prefetch(
                "revisions", queryset=ReviewRevision.objects.order_by("-pk")[:1], to_attr="latest"
            ),
        )
        .order_by("-updated_at", "-pk")
    )
    eligible = (
        Product.objects.filter(status=Product.Status.PUBLISHED)
        .filter(Exists(eligible_items(customer).filter(historical_product=OuterRef("pk"))))
        .prefetch_related("images")
    )
    purchases = purchase_items(customer).filter(historical_product=OuterRef("pk"))
    waiting = (
        eligible.annotate(
            purchase_date=Subquery(purchases.values("purchase_date")[:1]),
            delivery_date=Subquery(purchases.values("delivery_date")[:1]),
            purchase_snapshot=Subquery(purchases.values("snapshot")[:1]),
        )
        .filter(
            ~Exists(
                Review.objects.filter(
                    customer=customer, product_id=OuterRef("pk"), withdrawn_at__isnull=True
                )
            )
        )
        .order_by("pk")
    )
    page = Paginator(own, 10).get_page(request.GET.get("submitted"))
    waiting_page = Paginator(waiting, 10).get_page(request.GET.get("waiting"))
    for item in page:
        item.image = display_image(item.product) if item.product_id else None
        item.variation = historical_variation(item.evidence.snapshot)
        item.can_edit = False
    eligible_ids = set(
        eligible.filter(pk__in=[item.product_id for item in page]).values_list("pk", flat=True)
    )
    for item in page:
        item.can_edit = item.product_id in eligible_ids
    for product in waiting_page:
        product.review_image = display_image(product)
        product.variation = historical_variation(product.purchase_snapshot or {})
    return render(request, "reviews/history.html", {"submitted": page, "waiting": waiting_page})


@customer_required
@require_http_methods(["GET", "POST"])
def withdrawal(request, pk):
    review = get_object_or_404(
        Review.objects.select_related("product"), pk=pk, customer=request.customer_identity
    )
    if request.method == "POST":
        withdraw(request.customer_identity, review.pk)
        messages.success(request, _("Your review was withdrawn."))
        return redirect("reviews:history")
    return render(request, "reviews/withdraw.html", {"review": review})
