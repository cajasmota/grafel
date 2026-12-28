from django.urls import path

from . import views

urlpatterns = [
    path("api/v1/inspections/<int:pk>/notes/", views.notes),
    path("api/v1/users/", views.users),
    path("api/v2/users/", views.users_v2),
    path("api/v1/<str:x>/", views.one),
    path("billing/users/", views.billing_users),
    path("api/v1/widgets/", views.widgets),
    path("api/payers/", views.payers),
    path("api/remittance/<str:remittance_id>/lines/", views.remittance_lines),
    path("api/facilities/", views.facilities),
    path("api/claims/<str:claim_id>/", views.claim),
    path("api/claims/<str:claim_id>/pdf/", views.claim_pdf),
    path("api/v1/recents/<str:entity>/", views.recents),
    path("api/v1/recents/shops/", views.recents_shops),
    path("api/v1/recents/<str:entity>/<str:part>/", views.recents_part),
]
