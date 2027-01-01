from django.urls import include, path

from .views import home


urlpatterns = [
    path("a/", home),
    path("b/", include("loop_b")),
]
