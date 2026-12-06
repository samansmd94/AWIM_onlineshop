from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.utils.translation import gettext_lazy as _

from apps.accounts.forms import StaffAuthenticationForm
from apps.catalog.views import home

admin.site.login_form = StaffAuthenticationForm
admin.site.site_header = _("مدیریت پنل ادمین")
admin.site.site_title = _("مدیریت پنل ادمین")
admin.site.index_title = _("داشبورد مدیریت")

urlpatterns = [
    path("", home, name="home"),
    path("", include("apps.catalog.urls")),
    path("", include("apps.orders.urls")),
    path("payments/", include("apps.payments.urls")),
    path("cart/", include("apps.cart.urls")),
    path("wishlist/", include("apps.wishlist.urls")),
    path("admin/", admin.site.urls),
    path("account/reviews/", include("apps.reviews.urls")),
    path("account/", include("apps.accounts.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
