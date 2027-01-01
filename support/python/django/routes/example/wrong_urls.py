from django.urls import path

from other import url
from .views import home


def url(regex, view):
    pass


def go():
    pass


urlpatterns = [
    url(r"^other/$", home),
    path("fake/", go),
]
