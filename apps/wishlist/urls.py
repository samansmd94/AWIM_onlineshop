from django.urls import path

from . import views

app_name = "wishlist"
urlpatterns = [path("", views.page, name="page"), path("change/", views.action, name="action")]
