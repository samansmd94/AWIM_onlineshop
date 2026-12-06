from django.urls import path

from . import views

app_name = "payments"
urlpatterns = [
    path("start/<int:pk>/", views.start, name="start"),
    path("mock/<uuid:identifier>/", views.mock, name="mock"),
    path("callback/", views.callback, name="callback"),
]
