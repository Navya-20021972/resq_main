from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    admin_login,
    process_cctv_video,
    run_face_detection,
    MissingPersonViewSet,
    get_reference_by_email,
    get_report_by_reference,
)

router = DefaultRouter()
router.register(
    r"missing-persons",
    MissingPersonViewSet,
    basename="missing-person"
)

urlpatterns = [
    # ===== ADMIN AUTH =====
    path("admin/login/", admin_login, name="admin-login"),

    # ===== ADMIN ACTIONS =====
    path(
        "cctv/<int:video_id>/process/",
        process_cctv_video,
        name="process-cctv"
    ),
    path(
        "detect/<int:missing_person_id>/<int:video_id>/",
        run_face_detection,
        name="run-face-detection"
    ),

    # ===== USER SIDE =====
    path(
        "get-reference-by-email/<str:email>/",
        get_reference_by_email
    ),
    path(
        "reports/<uuid:reference_id>/",
        get_report_by_reference
    ),

    # ===== VIEWSETS =====
    path("", include(router.urls)),
]
@api_view(["GET"])
def admin_dashboard(request):
    total = MissingPerson.objects.count()
    pending = MissingPerson.objects.filter(status="Pending Investigation").count()
    processing = MissingPerson.objects.filter(status="Processing").count()
    found = MissingPerson.objects.filter(status="Detected").count()

    recent = MissingPerson.objects.order_by("-created_at")[:10]

    return Response({
        "stats": {
            "total_reports": total,
            "pending": pending,
            "processing": processing,
            "found": found,
        },
        "recent_reports": MissingPersonSerializer(recent, many=True).data
    })