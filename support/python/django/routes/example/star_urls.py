from django.urls import path

from .views import home


urlpatterns = [path("star-before/", home)]
urlpatterns = [*urlpatterns, path("star-after/", home)]
