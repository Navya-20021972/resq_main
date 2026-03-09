from django.contrib.auth import authenticate
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
import json
import uuid

from .models import MissingPerson, Student, CCTVVideo, Detection


# ── HELPERS ────────────────────────────────────────────────────────────────────

def get_token_from_request(request):
    auth = request.META.get('HTTP_AUTHORIZATION', '')
    if auth.startswith('Bearer '):
        return auth[7:]
    return None

def success(data, status_code=200):
    return JsonResponse(data, status=status_code)

def error(msg, status_code=400):
    return JsonResponse({'error': msg}, status=status_code)


# ── AUTH ───────────────────────────────────────────────────────────────────────

@csrf_exempt
@require_http_methods(["POST", "OPTIONS"])
def admin_login(request):
    if request.method == "OPTIONS":
        response = JsonResponse({})
        response["Access-Control-Allow-Origin"]  = "*"
        response["Access-Control-Allow-Methods"] = "POST, OPTIONS"
        response["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
        return response

    try:
        data     = json.loads(request.body)
        username = data.get('username', '').strip()
        password = data.get('password', '').strip()
    except Exception:
        return error('Invalid JSON', 400)

    if not username or not password:
        return error('Username and password required', 400)

    user = authenticate(username=username, password=password)
    if user and (user.is_staff or user.is_superuser):
        return success({
            'token':    f'token_{user.id}_{username}',
            'username': username,
            'message':  'Login successful'
        })
    return error('Invalid credentials or insufficient permissions', 401)


# ── USER PORTAL ────────────────────────────────────────────────────────────────

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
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
            'reference_id':      str(mp.reference_id),
            'name':              mp.name,
            'department':        mp.department,
            'dress_code':        mp.dress_code,
            'last_seen_location':mp.last_seen_location,
            'is_outsider':       mp.is_outsider,
            'status':            mp.status,
            'email':             mp.email,
            'photo':             mp.photo.url if mp.photo else None,
            'created_at':        mp.created_at.isoformat() if hasattr(mp, 'created_at') and mp.created_at else None,
            'message':           'Report submitted successfully',
        }, status=201)

    except Exception as e:
        return Response({'error': str(e)}, status=500)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_reference_by_email(request, email):
    try:
        reports = MissingPerson.objects.filter(email=email)
        if not reports.exists():
            return Response({'error': 'No reports found'}, status=404)
        return Response({'references': [str(r.reference_id) for r in reports]})
    except Exception as e:
        return Response({'error': str(e)}, status=500)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_report_details(request, reference_id):
    try:
        mp = MissingPerson.objects.get(reference_id=reference_id)
        return Response({
            'reference_id':      str(mp.reference_id),
            'name':              mp.name,
            'department':        mp.department,
            'dress_code':        mp.dress_code,
            'last_seen_location':mp.last_seen_location,
            'is_outsider':       mp.is_outsider,
            'status':            mp.status,
            'email':             mp.email,
            'photo':             mp.photo.url if mp.photo else None,
            'created_at':        mp.created_at.isoformat() if hasattr(mp, 'created_at') and mp.created_at else None,
        })
    except MissingPerson.DoesNotExist:
        return Response({'error': 'Report not found'}, status=404)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


@api_view(['GET'])
@permission_classes([AllowAny])
def check_status(request, reference_id):
    try:
        mp = MissingPerson.objects.get(reference_id=reference_id)
        detections = Detection.objects.filter(missing_person=mp) if hasattr(mp, 'detection_set') else []
        detected_locations = [
            {
                'location':   d.location if hasattr(d, 'location') else 'Unknown',
                'timestamp':  d.detected_at.isoformat() if hasattr(d, 'detected_at') and d.detected_at else '',
                'confidence': float(d.confidence) if hasattr(d, 'confidence') else 0.0,
            }
            for d in detections
        ]
        return Response({
            'reference_id':      str(mp.reference_id),
            'name':              mp.name,
            'status':            mp.status,
            'detected_locations':detected_locations,
            'message':           f'Current status: {mp.status}',
        })
    except MissingPerson.DoesNotExist:
        return Response({'error': 'Report not found'}, status=404)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


# ── ADMIN — DASHBOARD ──────────────────────────────────────────────────────────

@csrf_exempt
@api_view(['GET'])
@permission_classes([AllowAny])
def admin_dashboard_stats(request):
    try:
        all_reports = MissingPerson.objects.all()
        recent      = all_reports.order_by('-created_at')[:10]

        def mp_to_dict(mp):
            return {
                'reference_id':      str(mp.reference_id),
                'name':              mp.name,
                'department':        mp.department,
                'status':            mp.status,
                'is_outsider':       mp.is_outsider,
                'photo':             mp.photo.url if mp.photo else None,
                'created_at':        mp.created_at.isoformat() if hasattr(mp, 'created_at') and mp.created_at else None,
                'last_seen_location':mp.last_seen_location,
                'email':             mp.email,
            }

        stats = {
            'total_reports':  all_reports.count(),
            'pending':        all_reports.filter(status__icontains='pending').count(),
            'processing':     all_reports.filter(status__icontains='processing').count(),
            'found':          all_reports.filter(status__icontains='found').count(),
            'completed':      all_reports.filter(status__icontains='completed').count(),
            'total_students': Student.objects.count(),
            'total_videos':   CCTVVideo.objects.count() if CCTVVideo else 0,
        }

        return Response({
            'stats':          stats,
            'recent_reports': [mp_to_dict(mp) for mp in recent],
        })
    except Exception as e:
        return Response({'error': str(e)}, status=500)


@csrf_exempt
@api_view(['GET'])
@permission_classes([AllowAny])
def admin_get_reports(request):
    try:
        reports = MissingPerson.objects.all().order_by('-created_at')
        data = [{
            'reference_id':      str(mp.reference_id),
            'name':              mp.name,
            'department':        mp.department,
            'status':            mp.status,
            'is_outsider':       mp.is_outsider,
            'photo':             mp.photo.url if mp.photo else None,
            'created_at':        mp.created_at.isoformat() if hasattr(mp, 'created_at') and mp.created_at else None,
            'last_seen_location':mp.last_seen_location,
            'email':             mp.email,
            'dress_code':        mp.dress_code,
        } for mp in reports]
        return Response(data)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


@csrf_exempt
@api_view(['POST', 'PATCH'])
@permission_classes([AllowAny])
def admin_update_status(request, reference_id):
    try:
        mp = MissingPerson.objects.get(reference_id=reference_id)
        new_status = request.data.get('status', '')
        if not new_status:
            return Response({'error': 'Status is required'}, status=400)
        mp.status = new_status
        mp.save()
        return Response({'message': 'Status updated', 'status': mp.status})
    except MissingPerson.DoesNotExist:
        return Response({'error': 'Report not found'}, status=404)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


# ── ADMIN — STUDENTS ───────────────────────────────────────────────────────────

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def admin_add_student(request):
    try:
        student_id = request.data.get('student_id') or request.POST.get('student_id', '').strip()
        full_name  = request.data.get('full_name')  or request.POST.get('full_name', '').strip()
        department = request.data.get('department') or request.POST.get('department', '').strip()
        photo      = request.FILES.get('photo')

        if not student_id:
            return Response({'error': 'Student ID is required'}, status=400)
        if not full_name:
            return Response({'error': 'Full name is required'}, status=400)
        if not department:
            return Response({'error': 'Department is required'}, status=400)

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


@api_view(['GET'])
@permission_classes([AllowAny])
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


@csrf_exempt
@api_view(['DELETE'])
@permission_classes([AllowAny])
def admin_delete_student(request, pk):
    try:
        student = Student.objects.get(pk=pk)
        student.delete()
        return Response({'message': 'Student deleted'})
    except Student.DoesNotExist:
        return Response({'error': 'Student not found'}, status=404)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


# ── ADMIN — CCTV ───────────────────────────────────────────────────────────────

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def admin_upload_cctv(request):
    try:
        video    = request.FILES.get('video')
        location = request.data.get('location') or request.POST.get('location', '').strip()

        if not video:
            return Response({'error': 'Video file is required'}, status=400)
        if not location:
            return Response({'error': 'Location is required'}, status=400)

        cctv = CCTVVideo.objects.create(
            video=video,
            location=location,
        )

        return Response({
            'id':       cctv.id,
            'location': cctv.location,
            'message':  'CCTV video uploaded successfully',
        }, status=201)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


@api_view(['GET'])
@permission_classes([AllowAny])
def admin_get_cctv_videos(request):
    try:
        videos = CCTVVideo.objects.all().order_by('-id')
        data = [{
            'id':         v.id,
            'location':   v.location if hasattr(v, 'location') else '',
            'video':      v.video.url if v.video else None,
            'uploaded_at':v.uploaded_at.isoformat() if hasattr(v, 'uploaded_at') and v.uploaded_at else None,
        } for v in videos]
        return Response(data)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def process_cctv_video(request, video_id):
    try:
        video = CCTVVideo.objects.get(id=video_id)
        # AI processing stub — replace with real detection later
        return Response({'message': f'Processing started for video {video_id}', 'status': 'processing'})
    except CCTVVideo.DoesNotExist:
        return Response({'error': 'Video not found'}, status=404)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


# ── DETECTION ──────────────────────────────────────────────────────────────────

@api_view(['GET'])
@permission_classes([AllowAny])
def admin_get_detections(request):
    try:
        detections = Detection.objects.all().order_by('-id')
        data = [{
            'id':            d.id,
            'missing_person':str(d.missing_person.reference_id) if d.missing_person else None,
            'name':          d.missing_person.name if d.missing_person else '',
            'location':      d.location if hasattr(d, 'location') else '',
            'confidence':    float(d.confidence) if hasattr(d, 'confidence') else 0,
            'detected_at':   d.detected_at.isoformat() if hasattr(d, 'detected_at') and d.detected_at else None,
        } for d in detections]
        return Response(data)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def admin_run_detection(request):
    try:
        reference_id = request.data.get('reference_id')
        video_id     = request.data.get('video_id')

        if not reference_id:
            return Response({'error': 'reference_id is required'}, status=400)

        mp = MissingPerson.objects.get(reference_id=reference_id)

        # AI stub — returns mock result until PyTorch is ready
        return Response({
            'message':    'Detection queued successfully',
            'status':     'processing',
            'person':     mp.name,
            'reference':  str(mp.reference_id),
        })
    except MissingPerson.DoesNotExist:
        return Response({'error': 'Report not found'}, status=404)
    except Exception as e:
        return Response({'error': str(e)}, status=500)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def detect(request, missing_person_id, video_id):
    try:
        return Response({'message': 'Detection started', 'status': 'processing'})
    except Exception as e:
        return Response({'error': str(e)}, status=500)