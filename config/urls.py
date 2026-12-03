from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.utils.translation import gettext_lazy as _
from django.views.generic import TemplateView

from apps.accounts.forms import StaffAuthenticationForm

admin.site.login_form = StaffAuthenticationForm
admin.site.site_header = _("مدیریت پنل ادمین")
admin.site.site_title = _("مدیریت پنل ادمین")
admin.site.index_title = _("داشبورد مدیریت")

urlpatterns = [
    path("", TemplateView.as_view(template_name="home.html"), name="home"),
    path("admin/", admin.site.urls),
    path("account/", include("apps.accounts.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
