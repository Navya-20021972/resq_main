from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.viewsets import ModelViewSet
from django.contrib.auth import authenticate

from .models import MissingPerson, Student, CCTVVideo, Detection
from .serializers import (
    MissingPersonSerializer,
    StudentSerializer,
    CCTVVideoSerializer,
    DetectionSerializer,
)
import uuid


# ═══════════════════════════════════════════════════════════════
#  AI STUBS  (safe - no torch/ultralytics imported at startup)
# ═══════════════════════════════════════════════════════════════

def _extract_face_encoding(image_path):
    """Stub – replace with DeepFace call when AI is ready."""
    return None


def _compare_faces(enc1, enc2, threshold=0.6):
    """Stub – replace with actual comparison when AI is ready."""
    return False, 0.0


# ═══════════════════════════════════════════════════════════════
#  HELPER
# ═══════════════════════════════════════════════════════════════

def _status_message(status_value):
    messages = {
        "pending":    "Report received. Investigation will start soon.",
        "processing": "Checking student database and CCTV footage.",
        "found":      "Person detected in CCTV footage.",
        "completed":  "No match found yet.",
        "closed":     "Case closed.",
    }
    return messages.get(status_value, "Status unknown.")


# ═══════════════════════════════════════════════════════════════
#  VIEWSETS  (used by router in urls.py)
# ═══════════════════════════════════════════════════════════════

class MissingPersonViewSet(viewsets.ModelViewSet):
    queryset = MissingPerson.objects.all().order_by("-submitted_at")
    serializer_class = MissingPersonSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        qs = super().get_queryset()
        s = self.request.query_params.get("status")
        if s:
            qs = qs.filter(status=s)
        return qs


class MissingPersonAdminView(ModelViewSet):
    queryset = MissingPerson.objects.all().order_by("-submitted_at")
    serializer_class = MissingPersonSerializer
    permission_classes = [AllowAny]


class StudentAdminView(ModelViewSet):
    queryset = Student.objects.all()
    serializer_class = StudentSerializer
    permission_classes = [AllowAny]


class CCTVAdminView(ModelViewSet):
    queryset = CCTVVideo.objects.all().order_by("-uploaded_at")
    serializer_class = CCTVVideoSerializer
    permission_classes = [AllowAny]


# ═══════════════════════════════════════════════════════════════
#  CCTV CLASS-BASED VIEW
# ═══════════════════════════════════════════════════════════════

class CCTVUploadView(APIView):
    permission_classes = [AllowAny]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        serializer = CCTVVideoSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(processed=False)
            return Response(
                {
                    "message": "CCTV video uploaded successfully",
                    "video_id": serializer.instance.id,
                },
                status=status.HTTP_201_CREATED,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request):
        videos = CCTVVideo.objects.all().order_by("-uploaded_at")
        serializer = CCTVVideoSerializer(videos, many=True)
        return Response(serializer.data)


# ═══════════════════════════════════════════════════════════════
#  AUTH
# ═══════════════════════════════════════════════════════════════

@api_view(["POST"])
@permission_classes([AllowAny])
def admin_login(request):
    username = request.data.get("username")
    password = request.data.get("password")
    user = authenticate(request=request, username=username, password=password)
    if user is not None and user.is_staff:
        return Response({"success": True, "username": user.username})
    return Response(
        {"success": False, "error": "Invalid credentials"},
        status=status.HTTP_401_UNAUTHORIZED,
    )


# ═══════════════════════════════════════════════════════════════
#  USER-FACING APIs
# ═══════════════════════════════════════════════════════════════

@api_view(["POST"])
@permission_classes([AllowAny])
def submit_missing_person(request):
    try:
        reference_id = f"MP{uuid.uuid4().hex[:8].upper()}"
        mp = MissingPerson.objects.create(
            reference_id=reference_id,
            name=request.data.get("name", ""),
            photo=request.FILES.get("photo"),
            dress_code=request.data.get("dressCode", ""),
            department=request.data.get("department", ""),
            is_outsider=request.data.get("isOutsider") == "true",
            last_seen_location=request.data.get("lastSeenLocation", ""),
            submitter_email=request.data.get("submitterEmail", ""),
        )
        mp.status = "processing"
        mp.save()
        return Response(
            MissingPersonSerializer(mp).data,
            status=status.HTTP_201_CREATED,
        )
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET"])
@permission_classes([AllowAny])
def get_reference_by_email(request, email):
    # supports both field names: email / submitter_email
    records = MissingPerson.objects.filter(submitter_email=email)
    return Response({"references": [str(r.reference_id) for r in records]})


@api_view(["GET"])
@permission_classes([AllowAny])
def get_report_by_reference(request, reference_id):
    try:
        mp = MissingPerson.objects.get(reference_id=reference_id)
    except MissingPerson.DoesNotExist:
        return Response(
            {"error": "Invalid reference ID"},
            status=status.HTTP_404_NOT_FOUND,
        )
    return Response({
        "report": MissingPersonSerializer(mp).data,
        "backend_status": {
            "current_status": mp.status,
            "message": _status_message(mp.status),
        },
    })


@api_view(["GET"])
@permission_classes([AllowAny])
def check_status(request, reference_id):
    try:
        mp = MissingPerson.objects.get(reference_id=reference_id)
    except MissingPerson.DoesNotExist:
        return Response(
            {"error": "Invalid reference ID"},
            status=status.HTTP_404_NOT_FOUND,
        )
    detections = Detection.objects.filter(missing_person=mp)
    locations = [
        {
            "location": d.location,
            "timestamp": d.timestamp,
            "confidence": d.confidence_score,
            "latitude": d.latitude,
            "longitude": d.longitude,
        }
        for d in detections
    ]
    return Response({
        "status": mp.status,
        "is_student": mp.is_student,
        "detected_locations": locations,
        "message": (
            f"Found in {len(locations)} location(s)"
            if locations
            else "Processing CCTV footage..."
        ),
    })


# ═══════════════════════════════════════════════════════════════
#  ADMIN DASHBOARD
# ═══════════════════════════════════════════════════════════════

@api_view(["GET"])
@permission_classes([AllowAny])
def admin_dashboard_stats(request):
    recent = MissingPerson.objects.all().order_by("-submitted_at")[:10]
    return Response({
        "stats": {
            "total_reports": MissingPerson.objects.count(),
            "pending":       MissingPerson.objects.filter(status="pending").count(),
            "processing":    MissingPerson.objects.filter(status="processing").count(),
            "completed":     MissingPerson.objects.filter(status="completed").count(),
            "found":         MissingPerson.objects.filter(status="found").count(),
            "total_students": Student.objects.count(),
            "total_videos":   CCTVVideo.objects.count(),
        },
        "recent_reports": MissingPersonSerializer(recent, many=True).data,
    })


@api_view(["GET"])
@permission_classes([AllowAny])
def get_all_reports(request):
    reports = MissingPerson.objects.all().order_by("-submitted_at")
    return Response(MissingPersonSerializer(reports, many=True).data)


@api_view(["POST"])
@permission_classes([AllowAny])
def update_report_status(request, reference_id):
    try:
        mp = MissingPerson.objects.get(reference_id=reference_id)
        mp.status = request.data.get("status", mp.status)
        mp.save()
        return Response({"success": True, "status": mp.status})
    except MissingPerson.DoesNotExist:
        return Response({"error": "Not found"}, status=status.HTTP_404_NOT_FOUND)


# ═══════════════════════════════════════════════════════════════
#  ADMIN STUDENTS
# ═══════════════════════════════════════════════════════════════

@api_view(["POST"])
@permission_classes([AllowAny])
def add_student(request):
    try:
        student = Student.objects.create(
            student_id=request.data.get("student_id"),
            name=request.data.get("name"),
            department=request.data.get("department"),
            photo=request.FILES.get("photo"),
        )
        return Response(
            StudentSerializer(student).data,
            status=status.HTTP_201_CREATED,
        )
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET"])
@permission_classes([AllowAny])
def get_students(request):
    return Response(StudentSerializer(Student.objects.all(), many=True).data)


# ═══════════════════════════════════════════════════════════════
#  ADMIN CCTV
# ═══════════════════════════════════════════════════════════════

@api_view(["GET"])
@permission_classes([AllowAny])
def get_cctv_videos(request):
    videos = CCTVVideo.objects.all().order_by("-uploaded_at")
    return Response(CCTVVideoSerializer(videos, many=True).data)


@api_view(["POST"])
@permission_classes([AllowAny])
def process_cctv_video(request, video_id):
    try:
        video = CCTVVideo.objects.get(id=video_id)
        if video.processed:
            return Response(
                {"message": "Video already processed"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        # AI frame extraction will go here
        video.processed = True
        video.save()
        return Response({"message": "Video processed successfully", "frames_saved": 0})
    except CCTVVideo.DoesNotExist:
        return Response({"error": "Video not found"}, status=status.HTTP_404_NOT_FOUND)


# ═══════════════════════════════════════════════════════════════
#  ADMIN DETECTION
# ═══════════════════════════════════════════════════════════════

@api_view(["POST"])
@permission_classes([AllowAny])
def process_detection(request, reference_id):
    try:
        mp = MissingPerson.objects.get(reference_id=reference_id)
        mp.status = "completed"
        mp.save()
        return Response({
            "success": True,
            "detections_count": 0,
            "message": "Processing complete. AI detection will be enabled soon.",
        })
    except MissingPerson.DoesNotExist:
        return Response({"error": "Invalid reference ID"}, status=status.HTTP_404_NOT_FOUND)


@api_view(["POST"])
@permission_classes([AllowAny])
def run_detection(request):
    # AI imports done INSIDE function so they don't crash startup
    reference_id = request.data.get("reference_id")
    if not reference_id:
        return Response(
            {"error": "reference_id is required"},
            status=status.HTTP_400_BAD_REQUEST,
        )
    try:
        mp = MissingPerson.objects.get(reference_id=reference_id)
        mp.status = "completed"
        mp.save()
        return Response({"success": True, "detections_count": 0, "message": "Detection complete."})
    except MissingPerson.DoesNotExist:
        return Response({"error": "Invalid reference ID"}, status=status.HTTP_404_NOT_FOUND)


@api_view(["POST"])
@permission_classes([AllowAny])
def run_face_detection(request, missing_person_id, video_id):
    try:
        mp    = MissingPerson.objects.get(id=missing_person_id)
        video = CCTVVideo.objects.get(id=video_id)
        # Real AI detection will be wired here
        return Response({
            "message": "Face detection completed",
            "faces_detected": 0,
            "missing_person": mp.name,
            "video_location": video.location,
        })
    except MissingPerson.DoesNotExist:
        return Response({"error": "Missing person not found"}, status=404)
    except CCTVVideo.DoesNotExist:
        return Response({"error": "CCTV video not found"}, status=404)


@api_view(["GET"])
@permission_classes([AllowAny])
def admin_detection_map(request):
    detections = Detection.objects.all().order_by("-timestamp").select_related("missing_person")
    data = [
        {
            "id": d.id,
            "missing_person": d.missing_person.name,
            "reference_id":   d.missing_person.reference_id,
            "location":       d.location,
            "latitude":       d.latitude,
            "longitude":      d.longitude,
            "confidence":     d.confidence_score,
            "timestamp":      d.timestamp,
        }
        for d in detections
    ]
    return Response(data)


@api_view(["POST"])
@permission_classes([AllowAny])
def trigger_detection(request, person_id):
    try:
        mp = MissingPerson.objects.get(id=person_id)
        mp.status = "completed"
        mp.save()
        return Response({"success": True, "message": "Detection completed"})
    except MissingPerson.DoesNotExist:
        return Response({"error": "Not found"}, status=status.HTTP_404_NOT_FOUND)