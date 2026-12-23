from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.http import HttpResponseBadRequest
from django.urls import include, path
from django.utils.translation import gettext_lazy as _
from django.views.decorators.http import require_POST
from django.views.i18n import JavaScriptCatalog, set_language

from apps.accounts.forms import StaffAuthenticationForm
from apps.catalog.discovery_admin import diagnostics
from apps.catalog.seo import robots, sitemap
from apps.catalog.views import home
from apps.orders.operations import dashboard, desk
from config.health import live, ready

admin.site.login_form = StaffAuthenticationForm
admin.site.site_header = _("Administration panel")
admin.site.site_title = _("Administration panel")
admin.site.index_title = _("Administration dashboard")


@require_POST
def storefront_language(request):
    if request.POST.get("language") not in dict(settings.LANGUAGES):
        return HttpResponseBadRequest()
    return set_language(request)


urlpatterns = [
    path("admin/catalog-discovery/", admin.site.admin_view(diagnostics), name="catalog-discovery"),
    path("", home, name="home"),
    path("translations/javascript/", JavaScriptCatalog.as_view(), name="javascript-catalog"),
    path("translations/language/", storefront_language, name="storefront-language"),
    path("health/live/", live, name="health-live"),
    path("health/ready/", ready, name="health-ready"),
    path("robots.txt", robots, name="robots"),
    path("sitemap.xml", sitemap, name="sitemap"),
    path("", include("apps.catalog.urls")),
    path("", include("apps.orders.urls")),
    path("payments/", include("apps.payments.urls")),
    path("cart/", include("apps.cart.urls")),
    path("wishlist/", include("apps.wishlist.urls")),
    path("admin/operations/", admin.site.admin_view(dashboard), name="operations"),
    path("admin/operations/<int:pk>/", admin.site.admin_view(desk), name="order-desk"),
    path("admin/", admin.site.urls),
    path("account/reviews/", include("apps.reviews.urls")),
    path("account/", include("apps.accounts.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
