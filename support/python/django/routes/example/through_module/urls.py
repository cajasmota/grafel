import rest_framework.routers as drf
from django import urls
from rest_framework import routers

from .views import ModuleViewSet

router = routers.DefaultRouter()
router.register("through-module", ModuleViewSet)
other = drf.SimpleRouter()
other.register("through-alias", ModuleViewSet)
urlpatterns = [urls.path("m/", urls.include(router.urls)), urls.path("a/", urls.include(other.urls))]
