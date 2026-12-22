from django import forms
from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin, UserAdmin
from django.contrib.auth.forms import AdminUserCreationForm, UserChangeForm
from django.contrib.auth.models import Group, Permission
from django.utils.translation import gettext_lazy as _

from .forms import MobileFormField
from .models import User


class AccountCreationForm(AdminUserCreationForm):
    mobile = MobileFormField()

    class Meta(AdminUserCreationForm.Meta):
        model = User
        fields = ("mobile",)


class AccountChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = User


class PermissionChoices(forms.ModelMultipleChoiceField):
    def label_from_instance(self, obj):
        if obj.codename == "restore_archived_product" and obj.content_type.app_label == "catalog":
            return _("Can restore archived products to draft")
        return super().label_from_instance(obj)


class PermissionLabels:
    def formfield_for_manytomany(self, db_field, request, **kwargs):
        if db_field.remote_field.model is Permission:
            kwargs["form_class"] = PermissionChoices
        return super().formfield_for_manytomany(db_field, request, **kwargs)


admin.site.unregister(Group)


@admin.register(Group)
class LocalizedGroupAdmin(PermissionLabels, GroupAdmin):
    pass


@admin.register(User)
class AccountAdmin(PermissionLabels, UserAdmin):
    add_form = AccountCreationForm
    form = AccountChangeForm
    ordering = ("mobile",)
    search_fields = ("mobile", "first_name", "last_name", "email")
    list_display = ("mobile", "first_name", "last_name", "is_staff", "is_active")
    readonly_fields = ("mobile_verified_at", "last_login", "date_joined")
    fieldsets = (
        (None, {"fields": ("mobile", "password", "mobile_verified_at")}),
        (_("Personal information"), {"fields": ("first_name", "last_name", "email")}),
        (
            _("Permissions"),
            {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")},
        ),
        (_("Dates"), {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (None, {"classes": ("wide",), "fields": ("mobile", "password1", "password2")}),
    )

    def get_readonly_fields(self, request, obj=None):
        fields = super().get_readonly_fields(request, obj)
        return (*fields, "mobile") if obj else fields

    def has_add_permission(self, request):
        return request.user.is_superuser and super().has_add_permission(request)

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser and super().has_change_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser and super().has_delete_permission(request, obj)
