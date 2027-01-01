from django.urls import path

from .views import home


urlpatterns = [path("first/", home)]
urlpatterns += [path("second/", home)]
