from django.contrib import admin
from django.core.exceptions import PermissionDenied
from django.db import connection

from apps.catalog.bilingual import BilingualFields

from .models import PolicyRevision, StoreSettings


@admin.register(StoreSettings)
class SettingsAdmin(BilingualFields, admin.ModelAdmin):
    def has_add_permission(self, request):
        return super().has_add_permission(request) and not StoreSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def save_model(self, request, obj, form, change):
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(503105)")
        obj.save(force_insert=not change)


@admin.register(PolicyRevision)
class PolicyAdmin(BilingualFields, admin.ModelAdmin):
    list_display = ("page", "published", "created_at", "actor")
    list_filter = ("page", "published")

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def get_readonly_fields(self, request, obj=None):
        return () if request.user.has_perm("store.publish_policy") else ("published",)

    def save_model(self, request, obj, form, change):
        if change or (obj.published and not request.user.has_perm("store.publish_policy")):
            raise PermissionDenied
        obj.actor = request.user
        obj.save(force_insert=True)
