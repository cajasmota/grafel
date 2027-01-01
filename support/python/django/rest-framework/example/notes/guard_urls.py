from django.urls import include, path
from rest_framework.routers import DefaultRouter

from notes import guards

router = DefaultRouter()
router.register("guarded", guards.GuardedViewSet, basename="guarded")
router.register("conditional", guards.ConditionalViewSet, basename="conditional")
router.register("empty", guards.EmptyPermissionViewSet, basename="empty")
router.register("choice", guards.ChoiceViewSet, basename="choice")
router.register("super", guards.SuperPermissionViewSet, basename="super")
router.register("external", guards.ExternalSerializerViewSet, basename="external")
router.register("standard", guards.StandardPermissionViewSet, basename="standard")
router.register("retrieve", guards.RetrievePermissionViewSet, basename="retrieve")
router.register("misleading", guards.MisleadingViewSet, basename="misleading")
router.register("constant", guards.ConstantViewSet, basename="constant")
router.register("unknown", guards.UnknownConstantViewSet, basename="unknown")
router.register("ordered", guards.OrderedViewSet, basename="ordered")
router.register("listcmp", guards.ListCompareViewSet, basename="listcmp")

urlpatterns = [
    path("", include(router.urls)),
    path("plain-api/", guards.PlainAPIView.as_view()),
    path("secret-list/", guards.SecretListView.as_view()),
    path("secret-create/", guards.SecretCreateView.as_view()),
    path("guarded-fn/", guards.guarded_fn),
    path("perm-fn/", guards.perm_fn),
]
router.register("andnever", guards.AndNeverViewSet, basename="andnever")
router.register("andother", guards.AndOtherViewSet, basename="andother")
