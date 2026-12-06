from django.urls import path

from . import views

app_name = "orders"
urlpatterns = [
    path("checkout/", views.checkout, name="start"),
    path("checkout/address/new/", views.address, name="address_new"),
    path("checkout/address/<int:pk>/", views.address, name="address_edit"),
    path("checkout/<str:step>/", views.checkout, name="checkout"),
    path("orders/", views.history, name="history"),
    path("orders/<int:pk>/", views.detail, name="detail"),
    path("orders/<int:pk>/cancel/", views.cancel, name="cancel"),
]
