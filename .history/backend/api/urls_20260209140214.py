from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MissingPersonViewSet, get_reference_by_email
from django.urls import path, include
from .views import get_report_details, check_status

urlpatterns = [
    path("get-details/<uuid:reference_id>/", get_report_details),
    path("check-status/<uuid:reference_id>/", check_status),
]

router = DefaultRouter()
router.register(r"missing-persons", MissingPersonViewSet, basename="missing-person")

urlpatterns = [
    path("", include(router.urls)),
    path("get-reference-by-email/<str:email>/", get_reference_by_email),
]

