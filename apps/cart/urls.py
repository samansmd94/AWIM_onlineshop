from django.urls import path

from . import views

app_name = "cart"
urlpatterns = [
    path("", views.page, name="page"),
    path("clear/confirm/", views.confirm, name="confirm"),
    path("<str:action>/", views.action, name="action"),
]
