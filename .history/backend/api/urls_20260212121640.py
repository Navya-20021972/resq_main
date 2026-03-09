from django.urls import path, include
from rest_framework.routers import DefaultRouter
from django.urls import path
from .views import run_detection
from django.urls import path
from .views import CCTVUploadView

urlpatterns = [
    path("admin/cctv/upload/", CCTVUploadView.as_view(), name="cctv-upload"),
]

urlpatterns = [
    path("run-detection/", run_detection),
]

from .views import (
    MissingPersonViewSet,
    get_reference_by_email,
    get_report_by_reference,
)
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

urlpatterns = [
    path('admin/token/', TokenObtainPairView.as_view()),
    path('admin/token/refresh/', TokenRefreshView.as_view()),
]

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

from django.urls import path
from .views import process_cctv_video

urlpatterns = [
    path("cctv/<int:video_id>/process/", process_cctv_video),
]

from .models import MissingPerson, CCTVVideo, Detection
from .services.face_detection import detect_faces_from_frames


@api_view(["POST"])
@permission_classes([IsAdminUser])
def run_face_detection(request, missing_person_id, video_id):
    try:
        missing_person = MissingPerson.objects.get(id=missing_person_id)
        video = CCTVVideo.objects.get(id=video_id)

        results = detect_faces_from_frames(missing_person, video)

        for r in results:
            Detection.objects.create(
                missing_person=missing_person,
                cctv_video=video,
                detected_face=r["image_path"],
                confidence_score=r["confidence"],
                frame_number=0,  # optional
                timestamp=video.uploaded_at,
                location=video.location,
                latitude=video.latitude,
                longitude=video.longitude
            )

        return Response({
            "message": "Face detection completed",
            "faces_detected": len(results)
        })

    except MissingPerson.DoesNotExist:
        return Response({"error": "Missing person not found"}, status=404)
    except CCTVVideo.DoesNotExist:
        return Response({"error": "CCTV video not found"}, status=404)
