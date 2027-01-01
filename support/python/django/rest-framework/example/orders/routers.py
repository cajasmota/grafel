from rest_framework.routers import DefaultRouter, SimpleRouter

from . import views

router = DefaultRouter()
router.register(r"orders", views.OrderViewSet, basename="order")
router.register(r"reports", views.ReportViewSet, basename="report")
router.register(r"tags", views.TagViewSet, basename="tag")

alt_router = SimpleRouter()
alt_router.register(r"tags", views.TagViewSet, basename="alt-tag")
router.register(r"items", views.ItemViewSet, basename="item")
