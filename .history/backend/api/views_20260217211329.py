from django.contrib.auth import authenticate
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework import viewsets
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action

from .models import Student, MissingPerson, CCTVVideo, Detection
from .serializers import (
    StudentSerializer,
    MissingPersonSerializer,
)

# =====================================================
# VIEWSETS
# =====================================================

class StudentViewSet(ModelViewSet):
    queryset = Student.objects.all()
    serializer_class = StudentSerializer
    parser_classes = (MultiPartParser, FormParser)


class MissingPersonViewSet(viewsets.ModelViewSet):
    queryset = MissingPerson.objects.all()
    serializer_class = MissingPersonSerializer

    @action(detail=False, methods=['get'], url_path='by-reference/(?P<ref_id>[^/.]+)')
    def get_by_reference(self, request, ref_id=None):
        try:
            obj = MissingPerson.objects.get(reference_id=ref_id)
            serializer = self.get_serializer(obj)
            return Response(serializer.data)
        except MissingPerson.DoesNotExist:
            return Response({"error": "Not found"}, status=404)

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
# CCTV PROCESSING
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
# FACE DETECTION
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
# =====================================================
# PASTE THIS AT THE BOTTOM OF YOUR EXISTING views.py
# =====================================================

from django.views.decorators.csrf import csrf_exempt

# ── Submit missing person (user portal) ──────────────
@api_view(['POST'])
@permission_classes([])
def submit_missing_person(request):
    try:
        name               = request.data.get('name') or request.POST.get('name', '').strip()
        dress_code         = request.data.get('dressCode') or request.POST.get('dressCode', '').strip()
        department         = request.data.get('department') or request.POST.get('department', '').strip()
        is_outsider_raw    = request.data.get('isOutsider') or request.POST.get('isOutsider', 'false')
        is_outsider        = str(is_outsider_raw).lower() in ('true', '1', 'yes')
        last_seen_location = request.data.get('lastSeenLocation') or request.POST.get('lastSeenLocation', '').strip()
        submitter_email    = request.data.get('submitterEmail') or request.POST.get('submitterEmail', '').strip()
        photo              = request.FILES.get('photo')

        if not name:
            return Response({'error': 'Name is required'}, status=400)
        if not submitter_email:
            return Response({'error': 'Email is required'}, status=400)

        mp = MissingPerson.objects.create(
            name=name,
            dress_code=dress_code,
            department=department,
            is_outsider=is_outsider,
            last_seen_location=last_seen_location,
            email=submitter_email,
            photo=photo,
            status='Pending Investigation',
        )

        return Response({
            'reference_id':       str(mp.reference_id),
            'name':               mp.name,
            'department':         mp.department,
            'dress_code':         mp.dress_code,
            'last_seen_location': mp.last_seen_location,
            'is_outsider':        mp.is_outsider,
            'status':             mp.status,
            'email':              mp.email,
            'photo':              mp.photo.url if mp.photo else None,
            'created_at':         mp.created_at.isoformat() if hasattr(mp, 'created_at') and mp.created_at else None,
        }, status=201)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


# ── Check status (user portal) ────────────────────────
@api_view(['GET'])
@permission_classes([])
def check_status(request, reference_id):
    try:
        mp = MissingPerson.objects.get(reference_id=reference_id)
        return Response({
            'reference_id': str(mp.reference_id),
            'name':         mp.name,
            'status':       mp.status,
            'message':      f'Current status: {mp.status}',
            'detected_locations': [],
        })
    except MissingPerson.DoesNotExist:
        return Response({'error': 'Not found'}, status=404)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


# ── Admin dashboard stats ─────────────────────────────
@api_view(['GET'])
@permission_classes([])
def admin_dashboard_stats(request):
    try:
        all_reports = MissingPerson.objects.all()
        recent      = all_reports.order_by('-created_at')[:10]

        def mp_dict(mp):
            return {
                'reference_id':       str(mp.reference_id),
                'name':               mp.name,
                'department':         mp.department,
                'status':             mp.status,
                'is_outsider':        mp.is_outsider,
                'photo':              mp.photo.url if mp.photo else None,
                'created_at':         mp.created_at.isoformat() if hasattr(mp, 'created_at') and mp.created_at else None,
                'last_seen_location': mp.last_seen_location,
                'email':              mp.email,
            }

        return Response({
            'stats': {
                'total_reports':  all_reports.count(),
                'pending':        all_reports.filter(status__icontains='pending').count(),
                'processing':     all_reports.filter(status__icontains='processing').count(),
                'found':          all_reports.filter(status__icontains='found').count(),
                'completed':      all_reports.filter(status__icontains='completed').count(),
                'total_students': Student.objects.count(),
                'total_videos':   CCTVVideo.objects.count(),
            },
            'recent_reports': [mp_dict(mp) for mp in recent],
        })
    except Exception as e:
        return Response({'error': str(e)}, status=500)


# ── Admin get all reports ─────────────────────────────
@api_view(['GET'])
@permission_classes([])
def admin_get_reports(request):
    try:
        reports = MissingPerson.objects.all().order_by('-created_at')
        data = [{
            'reference_id':       str(mp.reference_id),
            'name':               mp.name,
            'department':         mp.department,
            'status':             mp.status,
            'is_outsider':        mp.is_outsider,
            'photo':              mp.photo.url if mp.photo else None,
            'created_at':         mp.created_at.isoformat() if hasattr(mp, 'created_at') and mp.created_at else None,
            'last_seen_location': mp.last_seen_location,
            'email':              mp.email,
            'dress_code':         mp.dress_code,
        } for mp in reports]
        return Response(data)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


# ── Admin update status ───────────────────────────────
@api_view(['POST', 'PATCH'])
@permission_classes([])
def admin_update_status(request, reference_id):
    try:
        mp = MissingPerson.objects.get(reference_id=reference_id)
        new_status = request.data.get('status', '')
        if not new_status:
            return Response({'error': 'Status required'}, status=400)
        mp.status = new_status
        mp.save()
        return Response({'message': 'Updated', 'status': mp.status})
    except MissingPerson.DoesNotExist:
        return Response({'error': 'Not found'}, status=404)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


# ── Admin add student ─────────────────────────────────
@api_view(['POST'])
@permission_classes([])
def admin_add_student(request):
    try:
        student_id = request.data.get('student_id') or request.POST.get('student_id', '').strip()
        full_name  = request.data.get('full_name')  or request.POST.get('full_name', '').strip()
        department = request.data.get('department') or request.POST.get('department', '').strip()
        photo      = request.FILES.get('photo')

        if not student_id:
            return Response({'error': 'Student ID required'}, status=400)
        if not full_name:
            return Response({'error': 'Full name required'}, status=400)
        if not department:
            return Response({'error': 'Department required'}, status=400)

        if Student.objects.filter(student_id=student_id).exists():
            return Response({'error': f'Student ID {student_id} already exists'}, status=400)

        student = Student.objects.create(
            student_id=student_id,
            full_name=full_name,
            department=department,
            photo=photo,
        )
        return Response({
            'id':         student.id,
            'student_id': student.student_id,
            'full_name':  student.full_name,
            'department': student.department,
            'photo':      student.photo.url if student.photo else None,
            'message':    'Student added successfully',
        }, status=201)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


# ── Admin get students ────────────────────────────────
@api_view(['GET'])
@permission_classes([])
def admin_get_students(request):
    try:
        students = Student.objects.all().order_by('full_name')
        data = [{
            'id':         s.id,
            'student_id': s.student_id,
            'full_name':  s.full_name,
            'department': s.department,
            'photo':      s.photo.url if s.photo else None,
        } for s in students]
        return Response(data)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


# ── Admin upload CCTV ─────────────────────────────────
@api_view(['POST'])
@permission_classes([])
def admin_upload_cctv(request):
    try:
        video    = request.FILES.get('video')
        location = request.data.get('location') or request.POST.get('location', '').strip()
        if not video:
            return Response({'error': 'Video required'}, status=400)
        if not location:
            return Response({'error': 'Location required'}, status=400)
        cctv = CCTVVideo.objects.create(video=video, location=location)
        return Response({'id': cctv.id, 'location': cctv.location, 'message': 'Uploaded'}, status=201)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


# ── Admin get CCTV videos ─────────────────────────────
@api_view(['GET'])
@permission_classes([])
def admin_get_cctv_videos(request):
    try:
        videos = CCTVVideo.objects.all().order_by('-id')
        data = [{
            'id':       v.id,
            'location': getattr(v, 'location', ''),
            'video':    v.video.url if v.video else None,
        } for v in videos]
        return Response(data)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


# ── Admin run detection (stub) ────────────────────────
@api_view(['POST'])
@permission_classes([])
def admin_run_detection(request, reference_id=None):
    try:
        ref = reference_id or request.data.get('reference_id')
        if not ref:
            return Response({'error': 'reference_id required'}, status=400)
        mp = MissingPerson.objects.get(reference_id=ref)
        # AI stub — replace with real detection later
        return Response({
            'message':          'Detection queued',
            'status':           'processing',
            'person':           mp.name,
            'reference_id':     str(mp.reference_id),
            'detections_count': 0,
        })
    except MissingPerson.DoesNotExist:
        return Response({'error': 'Report not found'}, status=404)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


# ── Admin get detections ──────────────────────────────
@api_view(['GET'])
@permission_classes([])
def admin_get_detections(request):
    try:
        detections = Detection.objects.all().order_by('-id')
        data = [{
            'id':            d.id,
            'missing_person': str(d.missing_person.reference_id) if d.missing_person else None,
            'name':           d.missing_person.name if d.missing_person else '',
            'confidence':     float(d.confidence_score) if hasattr(d, 'confidence_score') else 0,
            'location':       getattr(d, 'location', ''),
            'detected_at':    d.timestamp.isoformat() if hasattr(d, 'timestamp') and d.timestamp else None,
        } for d in detections]
        return Response(data)
    except Exception as e:
        return Response({'error': str(e)}, status=500)