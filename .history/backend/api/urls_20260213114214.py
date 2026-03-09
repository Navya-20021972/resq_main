from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import (
    # User APIs
    submit_missing_person,
    get_reference_by_email,
    get_report_by_reference,
    check_status,

    # Admin Auth
    admin_login,

    # Admin Dashboard
    admin_dashboard_stats,
    get_all_reports,
    update_report_status,

    # Admin Students
    add_student,
    get_students,

    # Admin CCTV
    CCTVUploadView,
    get_cctv_videos,
    process_cctv_video,

    # Admin Detection
    process_detection,
    run_detection,
    run_face_detection,
    admin_detection_map,

    # ViewSet
    MissingPersonViewSet,
)

# Router for ViewSet
router = DefaultRouter()
router.register(r'missing-persons', MissingPersonViewSet, basename='missing-person')

urlpatterns = [
    # ── User APIs ─────────────────────────────────────────────
    path('submit-missing-person/', submit_missing_person),
    path('get-reference-by-email/<str:email>/', get_reference_by_email),
    path('reports/<str:reference_id>/', get_report_by_reference),
    path('check-status/<str:reference_id>/', check_status),

    # ── Admin Auth ────────────────────────────────────────────
    path('admin/login/', admin_login),
    path('admin/token/', TokenObtainPairView.as_view()),
    path('admin/token/refresh/', TokenRefreshView.as_view()),

    # ── Admin Dashboard ───────────────────────────────────────
    path('admin/dashboard-stats/', admin_dashboard_stats),
    path('admin/get-reports/', get_all_reports),
    path('admin/update-status/<str:reference_id>/', update_report_status),

    # ── Admin Students ────────────────────────────────────────
    path('admin/add-student/', add_student),
    path('admin/get-students/', get_students),

    # ── Admin CCTV ────────────────────────────────────────────
    path('admin/cctv/upload/', CCTVUploadView.as_view()),
    path('admin/get-cctv-videos/', get_cctv_videos),
    path('cctv/<int:video_id>/process/', process_cctv_video),

    # ── Admin Detection ───────────────────────────────────────
    path('admin/process-detection/<str:reference_id>/', process_detection),
    path('admin/detections/', admin_detection_map),
    path('run-detection/', run_detection),
    path('detect/<int:missing_person_id>/<int:video_id>/', run_face_detection),

    # ── ViewSet Router ────────────────────────────────────────
    path('', include(router.urls)),
]