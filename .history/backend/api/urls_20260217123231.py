from django.urls import path
from . import views

urlpatterns = [
    # ── Auth ──────────────────────────────────────────────────
    path('admin/login/',         views.admin_login,         name='admin-login'),

    # ── User portal ───────────────────────────────────────────
    path('submit-missing-person/',              views.submit_missing_person,     name='submit-missing-person'),
    path('get-reference-by-email/<str:email>/', views.get_reference_by_email,    name='get-reference-by-email'),
    path('reports/<uuid:reference_id>/',        views.get_report_details,        name='get-report-details'),
    path('check-status/<str:reference_id>/',    views.check_status,              name='check-status'),

    # ── Admin — Reports ────────────────────────────────────────
    path('admin/dashboard-stats/',              views.admin_dashboard_stats,     name='admin-dashboard-stats'),
    path('admin/get-reports/',                  views.admin_get_reports,         name='admin-get-reports'),
    path('admin/update-status/<str:reference_id>/', views.admin_update_status,  name='admin-update-status'),

    # ── Admin — Students ──────────────────────────────────────
    path('admin/add-student/',                  views.admin_add_student,         name='admin-add-student'),
    path('admin/get-students/',                 views.admin_get_students,        name='admin-get-students'),
    path('admin/delete-student/<int:pk>/',      views.admin_delete_student,      name='admin-delete-student'),

    # ── Admin — CCTV ──────────────────────────────────────────
    path('admin/cctv/upload/',                  views.admin_upload_cctv,         name='admin-upload-cctv'),
    path('admin/get-cctv-videos/',              views.admin_get_cctv_videos,     name='admin-get-cctv-videos'),
    path('cctv/<int:video_id>/process/',        views.process_cctv_video,        name='process-cctv-video'),

    # ── Detection ─────────────────────────────────────────────
    path('detect/<int:missing_person_id>/<int:video_id>/', views.detect,        name='detect'),
    path('admin/detections/',                   views.admin_get_detections,      name='admin-detections'),
    path('admin/run-detection/',                views.admin_run_detection,       name='admin-run-detection'),
]