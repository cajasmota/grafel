from django.urls import path

from .views import home


urlpatterns = [path("appended/", home)]
urlpatterns.append(path("extra/", home))
