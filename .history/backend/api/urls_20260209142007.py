from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MissingPersonViewSet, get_reference_by_email

router = DefaultRouter()
router.register(r"missing-persons", MissingPersonViewSet, basename="missing-person")

urlpatterns = [
    path("", include(router.urls)),
    path("get-reference-by-email/<str:email>/", get_reference_by_email),
]


router = DefaultRouter()
router.register(r"missing-persons", MissingPersonViewSet, basename="missing-person")

urlpatterns = [
    path("", include(router.urls)),
    path("report/<uuid:reference_id>/", get_report_by_reference),
    path("report-status/<uuid:reference_id>/", get_report_status),
]
