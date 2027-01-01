import os

from django.conf import settings
from django.conf.urls import include, url
from django.contrib import admin
from django.urls import path, re_path

from . import other_urls
from .shared_urls import url_list
from .routers import own_router, router
from .views import feed, home


_patterns = [
    path("shop/", include("shop.urls")),
]


def get_paths():
    return [path("login/", home)]


def get_dynamic():
    return build_paths()


def build_paths():
    return []


urlpatterns = _patterns + router.urls + [
    path("base/", include(_patterns)),
    path("{}".format(settings.BASE_PATH), include(_patterns)),
    path(settings.MOUNT_PATH, include(_patterns)),
    path("other/", include("shop.urls")),
    path("named/", include(other_urls)),
    url(r"^legacy/login/$", home),
    re_path(r"^articles/feed/?$", feed),
    path("tuple/", include(("shop.urls", "shop"))),
    path("list/", include([path("inline/", home)])),
    path("fn/", include(get_paths())),
    path("dyn/", include(get_dynamic())),
    path("router/", include(router.urls)),
    path("own/", include(own_router.urls)),
    path("all/", include(other_urls)),
    path("first/", include("alias_urls")),
    path("second/", include("add_urls")),
    path("third/", include("append_urls")),
    path("fourth/", include("extend_urls")),
    path("fifth/", include("direct_urls")),
    path("sixth/", include("assign_urls")),
    path("seventh/", include("plus_urls")),
    path("eighth/", include(url_list)),
    path("loop/", include("loop_a")),
    path("admin/", admin.site.urls),
    path("missing/", include("missing.urls")),
    path("fake/", include("fake_urls")),
    path("wrong/", include("wrong_urls")),
]

urlpatterns += [
    path("module/", include("through_module.urls")),
    path("lookalike/", include("lookalike.urls")),
]

urlpatterns += [
    path(f"{settings.BASE_PATH}/f/", home),
    path(f"{settings.BASE_PATH}/{settings.MOUNT_PATH}/f2/", home),
    path("self/", include("self_add_urls")),
    path("radd/", include("router_add_urls")),
    path("star/", include("star_urls")),
    path("suffix/", include("suffix_urls")),
    path("target/", include("target_urls")),
]

if settings.DEBUG:
    urlpatterns += [path("debug/", home)]

urlpatterns += [
    path("percent/%s/" % settings.BASE_PATH, home),
    path("pair/%s/%d/" % (settings.BASE_PATH, 3), home),
    path("named/%(x)s/" % values, home),
    path(f"braces/{{x}}/{settings.BASE_PATH}/", home),
]
