from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import path, reverse
from django.utils.html import format_html
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy
from django.views.decorators.http import require_http_methods

from .models import Review, ReviewModerationHistory, ReviewReply, ReviewRevision
from .services import moderate


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("product", "customer", "status", "updated_at", "moderation_link")
    list_filter = ("revisions__state", "withdrawn_at")
    search_fields = ("product__title", "customer__first_name", "customer__last_name")
    list_select_related = ("product", "customer", "published")
    list_per_page = 30
    readonly_fields = (
        "customer",
        "product",
        "evidence",
        "published",
        "withdrawn_at",
        "created_at",
        "updated_at",
        "moderation_link",
    )

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("revisions")

    @admin.display(description=gettext_lazy("Status"))
    def status(self, obj):
        if obj.withdrawn_at:
            return _("Withdrawn")
        latest = next(iter(obj.revisions.all()), None)
        if obj.published_id and latest and latest.state == "pending":
            return _("Edit pending approval")
        return _("Published") if obj.published_id else latest.get_state_display() if latest else "—"

    @admin.display(description=gettext_lazy("Moderation"))
    def moderation_link(self, obj):
        return format_html(
            '<a href="{}">{}</a>',
            reverse("admin:review_moderate", args=[obj.pk]),
            _("Moderate review"),
        )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def get_urls(self):
        return [
            path(
                "<int:pk>/moderate/",
                self.admin_site.admin_view(require_http_methods(["GET", "POST"])(self.moderation)),
                name="review_moderate",
            )
        ] + super().get_urls()

    def moderation(self, request, pk):
        if not self.has_change_permission(request):
            raise PermissionDenied
        review = get_object_or_404(
            Review.objects.select_related("product", "customer", "evidence__order", "published"),
            pk=pk,
        )
        if request.method == "POST":
            try:
                moderate(
                    request.user,
                    pk,
                    request.POST.get("action"),
                    request.POST.get("revision"),
                    request.POST.get("reason", ""),
                    request.POST.get("reply", ""),
                )
            except (ValidationError, ValueError) as exc:
                messages.error(request, str(exc))
            else:
                messages.success(request, _("Action recorded."))
            return redirect("admin:review_moderate", pk)
        return render(
            request,
            "reviews/admin.html",
            {
                **self.admin_site.each_context(request),
                "title": _("Moderate review"),
                "review": review,
                "revisions": review.revisions.all(),
                "history": review.history.select_related("actor", "revision").order_by("-pk"),
            },
        )


class HistoricalAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


admin.site.register(ReviewRevision, HistoricalAdmin)
admin.site.register(ReviewModerationHistory, HistoricalAdmin)
admin.site.register(ReviewReply, HistoricalAdmin)
