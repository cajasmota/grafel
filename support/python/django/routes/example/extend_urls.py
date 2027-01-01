from django.urls import path

from .views import home


urlpatterns = [path("extended/", home)]
urlpatterns.extend([path("more/", home)])
