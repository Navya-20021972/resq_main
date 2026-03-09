from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    StudentViewSet,
    MissingPersonViewSet,
    admin_login,
    process_cctv_video,
    run_face_detection,
    get_reference_by_email,
    get_report_by_reference,
    admin_dashboard,
)

router = DefaultRouter()
router.register(r"students", StudentViewSet)
router.register(r"missing-persons", MissingPersonViewSet)

urlpatterns = [
    # ===== ADMIN AUTH =====
    path("admin/login/", admin_login, name="admin-login"),

    # ===== ADMIN ACTIONS =====
    path("cctv/<int:video_id>/process/", process_cctv_video),
    path("detect/<int:missing_person_id>/<int:video_id>/", run_face_detection),

    # ===== USER SIDE =====
    path("get-reference-by-email/<str:email>/", get_reference_by_email),
    path("reports/<uuid:reference_id>/", get_report_by_reference),

    # ===== DASHBOARD =====
    path("admin/dashboard/", admin_dashboard),

    # ===== VIEWSETS =====
    path("", include(router.urls)),
]
