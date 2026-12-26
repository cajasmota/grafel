from django.conf import settings
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from core import views

router = DefaultRouter()
router.register(r"auth/login", views.LoginViewSet, basename="auth-login")
router.register(
    r"auth/update_password",
    views.UpdatePasswordViewSet,
    basename="auth-update_password",
)
_notification_list = views.NotificationViewSet.as_view({
    'get': 'list',
    'delete': 'delete_all',
})
_mark = views.NotificationViewSet.as_view({'post': 'mark_all_read'})
urlpatterns = [
    path("", include(router.urls)),
    path("notifications/", _notification_list, name="notifications-list"),
    path("notifications/mark-all-read/", _mark, name="n"),
    path("notifications/test/", views.trigger_test_notification, name="t"),
]
if settings.DEBUG:
    urlpatterns += [path("debug/", views.debug)]
