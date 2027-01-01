from django.urls import path
from rest_framework.urlpatterns import format_suffix_patterns

from .views import home


urlpatterns = [path("suffix/", home)]
urlpatterns = format_suffix_patterns(urlpatterns)
