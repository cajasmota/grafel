from rest_framework.routers import DefaultRouter

from .viewsets import ItemViewSet


class OwnRouter(DefaultRouter):
    pass


router = DefaultRouter()
router.register(r"things", ItemViewSet)
own_router = OwnRouter()
own_router.register(r"items", ItemViewSet)
