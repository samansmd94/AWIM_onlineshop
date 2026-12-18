from django.urls import path

from . import views

app_name = "catalog"
urlpatterns = [
    path("department/<slug:key>/", views.department_landing, name="department"),
    path("recent/", views.recent_products, name="recent"),
    path("compare/", views.compare, name="compare"),
    path("product/<str:slug>/quick/", views.quick_view, name="quick"),
    path("products/", views.listing, name="products"),
    path("category/<str:slug>/", views.listing, name="category"),
    path("offers/", views.listing, {"offers": True}, name="offers"),
    path("search/", views.listing, name="search"),
    path("suggestions/", views.suggestions, name="suggestions"),
    path("product/<str:slug>/selection/", views.variant_selection, name="selection"),
    path("product/<str:slug>/", views.detail, name="detail"),
    path("info/<slug:slug>/", views.information, name="info"),
]
