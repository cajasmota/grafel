from django.urls import include, path, re_path

from . import views
from .routers import router

urlpatterns = [
    path("", include(router.urls)),
    re_path(r"^archive/(?P<year>[0-9]{4})/$", views.archive),
    re_path(r"^files/(?P<path>.*)$", views.files),
    re_path(r"^item/([0-9]+)/$", views.ping),
    re_path(r"^(?:a|b)/$", views.ping),
    re_path(r"^files/\.well-known\-path/$", views.ping),
    re_path(r"^odd/(?P<token>a\)b[()]+c)/$", views.ping),
    re_path(r"^open/([0-9]+/$", views.ping),
    path("", include("notes.items_urls")),
]
