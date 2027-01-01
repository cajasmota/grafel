from own_routers import DefaultRouter

from .views import LookViewSet

router = DefaultRouter()
router.register("lookalike", LookViewSet)
urlpatterns = router.urls
