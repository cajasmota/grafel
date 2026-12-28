from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r"notes", views.NoteViewSet, basename="notes")
router.register(r"companies/(?P<company_pk>\d+)/notes", views.NoteViewSet, basename="company-notes")
