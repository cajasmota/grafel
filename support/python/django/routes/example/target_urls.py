from django.urls import include, path

from .views import home


target = "shop_urls"
urlpatterns = [path("t/", include(target))]
