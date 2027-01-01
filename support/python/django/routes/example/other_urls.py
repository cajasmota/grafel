from django.urls import path

from .views import home


_entries = [
    path("aliased/", home),
]


def get_urls():
    return [path("from-fn/", home)]


urlpatterns = [
    path("one/", home),
    path("fnuris/", home),
]
