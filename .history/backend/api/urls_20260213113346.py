from django.urls import path, include
from rest_framework.routers import DefaultRouter
from django.urls import path
from .views import admin_detection_map, run_detection
from django.urls import path
from .views import CCTVUploadView
from django.contrib.auth import authenticate
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

@api_view(["POST"])
def admin_login(request):
    username = request.data.get("username")
    password = request.data.get("password")

    user = authenticate(
        request=request,
        username=username,
        password=password
    )

    if user is not None and user.is_staff:
        return Response({
            "success": True,
            "username": user.username
        })

    return Response(
        {"success": False, "error": "Invalid credentials"},
        status=status.HTTP_401_UNAUTHORIZED
    )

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

path("admin/detections/", admin_detection_map),
