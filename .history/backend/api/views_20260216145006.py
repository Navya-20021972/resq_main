from django.contrib.auth import authenticate

from rest_framework import status, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from .models import Student
from .serializers import StudentSerializer

from .models import Student, MissingPerson, CCTVVideo, Detection
from .serializers import (
    StudentSerializer,
    MissingPersonSerializer,
    CCTVVideoSerializer,
)
from rest_framework.routers import DefaultRouter
from .views import MissingPersonViewSet, StudentViewSet

router = DefaultRouter()
router.register(r'missing-persons', MissingPersonViewSet)
router.register(r'students', StudentViewSet)

urlpatterns = router.urls

# =====================================================
# ADMIN LOGIN
# =====================================================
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


# =====================================================
# ADMIN VIEWSETS
# =====================================================
class MissingPersonViewSet(ModelViewSet):
    queryset = MissingPerson.objects.all().order_by("-created_at")
    serializer_class = MissingPersonSerializer


# =====================================================
# CCTV PROCESSING (SAFE IMPORT)
# =====================================================
@api_view(["POST"])
@permission_classes([IsAdminUser])
def process_cctv_video(request, video_id):
    try:
        from .services.video_processing import extract_frames

        video = CCTVVideo.objects.get(id=video_id)

        if video.processed:
            return Response(
                {"message": "Video already processed"},
                status=status.HTTP_400_BAD_REQUEST
            )

        frames_count = extract_frames(video)
        video.processed = True
        video.save()

        return Response({
            "message": "Frames extracted successfully",
            "frames_saved": frames_count
        })

    except CCTVVideo.DoesNotExist:
        return Response(
            {"error": "Video not found"},
            status=status.HTTP_404_NOT_FOUND
        )


# =====================================================
# FACE DETECTION (SAFE IMPORT – avoids torch crash)
# =====================================================
@api_view(["POST"])
@permission_classes([IsAdminUser])
def run_face_detection(request, missing_person_id, video_id):
    try:
        from .services.face_detection import detect_faces_from_frames

        missing_person = MissingPerson.objects.get(id=missing_person_id)
        video = CCTVVideo.objects.get(id=video_id)

        results = detect_faces_from_frames(missing_person, video)

        for r in results:
            Detection.objects.create(
                missing_person=missing_person,
                cctv_video=video,
                detected_face=r["image_path"],
                confidence_score=r["confidence"],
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


# =====================================================
# USER QUERIES
# =====================================================
@api_view(["GET"])
def get_reference_by_email(request, email):
    records = MissingPerson.objects.filter(email=email)

    references = [str(r.reference_id) for r in records]
    return Response({"references": references})


@api_view(["GET"])
def get_report_by_reference(request, reference_id):
    try:
        report = MissingPerson.objects.get(reference_id=reference_id)
    except MissingPerson.DoesNotExist:
        return Response(
            {"error": "Invalid reference ID"},
            status=status.HTTP_404_NOT_FOUND
        )

    serializer = MissingPersonSerializer(report)
    return Response(serializer.data)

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

