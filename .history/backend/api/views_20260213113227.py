from rest_framework import viewsets
from .models import MissingPerson
from .serializers import MissingPersonSerializer
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import MissingPerson
from .serializers import MissingPersonSerializer
from django.contrib.auth import authenticate
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework import viewsets
from .models import Student, MissingPerson, CCTVVideo, Detection
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework import status

from .models import CCTVVideo
from .services.video_processing import extract_frames

from .models import MissingPerson, CCTVVideo, Detection
from .services.face_detection import detect_faces_from_frames

@api_view(["GET"])
@permission_classes([IsAdminUser])
def admin_detection_map(request):
    detections = Detection.objects.all().order_by("-timestamp")
    serializer = DetectionMapSerializer(detections, many=True)
    return Response(serializer.data)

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

from .serializers import (
    StudentSerializer,
    MissingPersonSerializer,
    CCTVVideoSerializer,
    DetectionSerializer,
)

class MissingPersonAdminView(ModelViewSet):
    queryset = MissingPerson.objects.all().order_by("-created_at")
    serializer_class = MissingPersonSerializer

class StudentAdminView(ModelViewSet):
    queryset = Student.objects.all()
    serializer_class = StudentSerializer

class CCTVAdminView(ModelViewSet):
    queryset = CCTVVideo.objects.all().order_by("-uploaded_at")
    serializer_class = CCTVVideoSerializer

@api_view(["POST"])
def admin_login(request):
    username = request.data.get("username")
    password = request.data.get("password")

    user = authenticate(username=username, password=password)

    if user and user.is_staff:
        return Response({"success": True})

    return Response({"success": False}, status=401)

from rest_framework.decorators import api_view
from rest_framework.response import Response

@api_view(["POST"])
def run_detection(request):
    # 🔥 import INSIDE function
    from .services.video_processing import extract_frames
    from .services.face_detection import detect_faces

    return Response({"status": "AI pipeline ready"})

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

    return Response({
        "report": serializer.data,
        "backend_status": {
            "current_status": report.status,
            "message": _status_message(report.status)
        }
    })
def _status_message(status_value):
    messages = {
        "Pending Investigation": "Report received. Investigation will start soon.",
        "Processing": "Checking student database and CCTV footage.",
        "Detected": "Person detected in CCTV footage.",
        "Not Detected": "No match found yet.",
        "Closed": "Case closed."
    }
    return messages.get(status_value, "Status unknown")


@api_view(["GET"])
def get_reference_by_email(request, email):
    records = MissingPerson.objects.filter(email=email)

    if not records.exists():
        return Response({"references": []})

    reference_ids = [str(r.reference_id) for r in records]
    return Response({"references": reference_ids})

class MissingPersonViewSet(viewsets.ModelViewSet):
    queryset = MissingPerson.objects.all().order_by("-created_at")
    serializer_class = MissingPersonSerializer
from rest_framework.decorators import api_view


@api_view(["POST"])
def trigger_detection(request, person_id):
    success = run_detection(person_id)
    return Response({
        "success": success,
        "message": "Detection completed"
    })
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework import status

from .models import CCTVVideo
from .serializers import CCTVVideoSerializer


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
