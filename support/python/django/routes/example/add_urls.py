from django.urls import path

from .routers import router
from .views import home


urlpatterns = [path("added/", home)] + router.urls
