from django.urls import include, path

from . import views
from .routers import alt_router, router

urlpatterns = [
    path("", include(router.urls)),
    path("orders/<int:id>/", views.order_detail),
    path("ping/", views.ping),
    path("send/", views.OrderView.as_view()),
    path("v1/", include(alt_router.urls)),
    path("v2/", include(alt_router.urls)),
    path("broken/", include("missing.urls")),
    path("gone/", views.not_there),
]
