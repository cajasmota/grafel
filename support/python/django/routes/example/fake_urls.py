from django.urls import path

from .views import home


def url(regex, view):
    pass


urlpatterns = [
    url(r"^project-url/$", home),
    path("ok/", home),
]
