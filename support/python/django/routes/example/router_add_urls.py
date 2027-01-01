from django.urls import path

from .routers import router
from .views import home


urlpatterns = [path("plain/", home)]
urlpatterns = urlpatterns + router.urls
