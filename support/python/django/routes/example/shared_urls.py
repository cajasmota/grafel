from django.urls import path

from .views import home


url_list = [path("imported/", home)]
