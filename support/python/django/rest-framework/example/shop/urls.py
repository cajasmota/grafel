from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path

from orders import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("orders.urls")),
    path("", include("notes.urls")),
    path("api/v1/", include("core.routers")),
    path("guard/", include("notes.guard_urls")),
    path("api/docs/", include_docs_urls(title="Shop", description="..")),
    re_path(r"^x/(?P<id>\d+)/$", views.order_detail),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
