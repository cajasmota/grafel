from django.urls import path

from .views import home


urlpatterns = [path("before/", home)]
urlpatterns = urlpatterns + [path("after/", home)]
