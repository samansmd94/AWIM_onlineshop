from django.urls import path

from . import views

app_name = "reviews"
urlpatterns = [
    path("", views.history, name="history"),
    path("product/<int:product_id>/", views.form, name="form"),
    path("<int:pk>/withdraw/", views.withdrawal, name="withdraw"),
]
