from django.urls import path

from .views import home


_entries = [path("alias/", home)]
urlpatterns = _entries
