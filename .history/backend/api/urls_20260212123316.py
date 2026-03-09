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

from .views import run_face_detection

urlpatterns += [
    path(
        "detect/<int:missing_person_id>/<int:video_id>/",
        run_face_detection
    ),
]

@api_view(["GET"])
@permission_classes([IsAdminUser])
def admin_detection_map(request):
    detections = Detection.objects.all().order_by("-timestamp")
    serializer = DetectionMapSerializer(detections, many=True)
    return Response(serializer.data)