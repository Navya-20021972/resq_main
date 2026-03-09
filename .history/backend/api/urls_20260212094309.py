from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    MissingPersonViewSet,
    get_reference_by_email,
    get_report_by_reference,
)

router = DefaultRouter()
router.register(r"missing-persons", MissingPersonViewSet, basename="missing-person")

urlpatterns = [
    path("", include(router.urls)),
    path("get-reference-by-email/<str:email>/", get_reference_by_email),
    path("reports/<uuid:reference_id>/", get_report_by_reference),
]
from .views import admin_login

urlpatterns = [
    path("admin/login/", admin_login),
]
from rest_framework.routers import DefaultRouter

router = DefaultRouter()
router.register("admin/missing", MissingPersonAdminView)
router.register("admin/students", StudentAdminView)
router.register("admin/cctv", CCTVAdminView)

urlpatterns += router.urls
