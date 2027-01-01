from django.urls import include, path

from .views import home


urlpatterns = [
    path("b/", home),
    path("a/", include("loop_a")),
]
