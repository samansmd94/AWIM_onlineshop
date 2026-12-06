from django.contrib import admin

from .models import PaymentAttempt


@admin.register(PaymentAttempt)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        "order",
        "identifier",
        "provider",
        "environment",
        "amount",
        "state",
        "reference",
        "verified_at",
    )
    list_select_related = ("order",)
    list_filter = ("state", "provider", "environment")
    search_fields = ("identifier", "authority", "reference", "=order__pk")
    readonly_fields = tuple(f.name for f in PaymentAttempt._meta.fields)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
