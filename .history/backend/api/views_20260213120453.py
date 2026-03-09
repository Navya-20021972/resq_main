from django.contrib.auth import authenticate

from rest_framework import status, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser

from .models import Student, MissingPerson, CCTVVideo, Detection
from .serializers import (
    StudentSerializer,
    MissingPersonSerializer,
    CCTVVideoSerializer,
    DetectionSerializer,
)

from .services.video_processing import extract_frames
from .services.face_detection import detect_faces_from_frames


# ================= ADMIN LOGIN =================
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


# ================= ADMIN VIEWSETS =================
class MissingPersonAdminView(ModelViewSet):
    queryset = MissingPerson.objects.all().order_by("-created_at")
    serializer_class = MissingPersonSerializer
    permission_classes = [IsAdminUser]


class StudentAdminView(ModelViewSet):
    queryset = Student.objects.all()
    serializer_class = StudentSerializer
    permission_classes = [IsAdminUser]


class CCTVAdminView(ModelViewSet):
    queryset = CCTVVideo.objects.all().order_by("-uploaded_at")
    serializer_class = CCTVVideoSerializer
    permission_classes = [IsAdminUser]


# ================= CCTV PROCESSING =================
@api_view(["POST"])
@permission_classes([IsAdminUser])
def process_cctv_video(request, video_id):
    try:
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


# ================= FACE DETECTION =================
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


# ================= CCTV UPLOAD =================
class CCTVUploadView(APIView):
    permission_classes = [IsAdminUser]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        serializer = CCTVVideoSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(processed=False)
            return Response(
                {
                    "message": "CCTV video uploaded successfully",
                    "video_id": serializer.instance.id
                },
                status=status.HTTP_201_CREATED
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
