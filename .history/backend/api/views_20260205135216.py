# backend/api/views.py
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from .models import MissingPerson, Student, CCTVVideo, Detection
from .serializers import (
    MissingPersonSerializer, StudentSerializer, 
    CCTVVideoSerializer, DetectionSerializer
)
import uuid

# TEMPORARILY COMMENT OUT AI IMPORTS
# from .ai.detect import detect_faces
# from .ai.recognize import extract_face_encoding, compare_faces
# from .ai.video_to_frames import extract_frames_from_video


# Temporary stub functions (until AI is working)
def extract_face_encoding(image_path):
    """Temporary stub - returns None"""
    return None

def compare_faces(enc1, enc2, threshold=0.6):
    """Temporary stub - returns False"""
    return False, 0.0

def verify_against_student_database(face_encoding):
    """Temporary stub"""
    return None, 0.0

def process_video_for_detection(missing_person, cctv_video):
    """Temporary stub"""
    return []


# API Views
@api_view(['POST'])
@permission_classes([AllowAny])
def submit_missing_person(request):
    """Submit a missing person report"""
    try:
        reference_id = f"MP{uuid.uuid4().hex[:8].upper()}"
        
        missing_person = MissingPerson.objects.create(
            reference_id=reference_id,
            name=request.data.get('name'),
            photo=request.FILES.get('photo'),
            dress_code=request.data.get('dressCode'),
            department=request.data.get('department'),
            is_outsider=request.data.get('isOutsider') == 'true',
            last_seen_location=request.data.get('lastSeenLocation'),
            submitter_email=request.data.get('submitterEmail')
        )
        
        # AI features temporarily disabled
        missing_person.status = 'processing'
        missing_person.save()
        
        serializer = MissingPersonSerializer(missing_person)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_reference_by_email(request, email):
    """Get all reference IDs for an email"""
    missing_persons = MissingPerson.objects.filter(submitter_email=email)
    references = [mp.reference_id for mp in missing_persons]
    return Response({'references': references})


@api_view(['GET'])
@permission_classes([AllowAny])
def get_details(request, reference_id):
    """Get details of a missing person report"""
    try:
        missing_person = MissingPerson.objects.get(reference_id=reference_id)
        serializer = MissingPersonSerializer(missing_person)
        return Response(serializer.data)
    except MissingPerson.DoesNotExist:
        return Response({'error': 'Invalid reference ID'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([AllowAny])
def check_status(request, reference_id):
    """Check detection status of a missing person"""
    try:
        missing_person = MissingPerson.objects.get(reference_id=reference_id)
        detections = Detection.objects.filter(missing_person=missing_person)
        
        detected_locations = []
        for detection in detections:
            detected_locations.append({
                'location': detection.location,
                'timestamp': detection.timestamp,
                'confidence': detection.confidence_score,
                'latitude': detection.latitude,
                'longitude': detection.longitude
            })
        
        return Response({
            'status': missing_person.status,
            'is_student': missing_person.is_student,
            'detected_locations': detected_locations,
            'message': f"Found in {len(detected_locations)} location(s)" if detected_locations else "Processing CCTV footage..."
        })
    
    except MissingPerson.DoesNotExist:
        return Response({'error': 'Invalid reference ID'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([AllowAny])
def admin_login(request):
    """Admin login"""
    username = request.data.get('username')
    password = request.data.get('password')
    
    user = authenticate(username=username, password=password)
    
    if user and user.is_staff:
        return Response({
            'success': True,
            'username': user.username,
            'message': 'Login successful'
        })
    else:
        return Response({'error': 'Invalid credentials or not an admin user'}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['GET'])
@permission_classes([AllowAny])
def admin_dashboard_stats(request):
    """Get admin dashboard statistics"""
    total_reports = MissingPerson.objects.count()
    pending = MissingPerson.objects.filter(status='pending').count()
    processing = MissingPerson.objects.filter(status='processing').count()
    completed = MissingPerson.objects.filter(status='completed').count()
    found = MissingPerson.objects.filter(status='found').count()
    
    recent_reports = MissingPerson.objects.all()[:10]
    serializer = MissingPersonSerializer(recent_reports, many=True)
    
    return Response({
        'stats': {
            'total_reports': total_reports,
            'pending': pending,
            'processing': processing,
            'completed': completed,
            'found': found
        },
        'recent_reports': serializer.data
    })


@api_view(['POST'])
@permission_classes([AllowAny])
def add_student(request):
    """Add student to database"""
    try:
        student = Student.objects.create(
            student_id=request.data.get('student_id'),
            name=request.data.get('name'),
            department=request.data.get('department'),
            photo=request.FILES.get('photo')
        )
        
        serializer = StudentSerializer(student)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_students(request):
    """Get all students"""
    students = Student.objects.all()
    serializer = StudentSerializer(students, many=True)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([AllowAny])
def upload_cctv_video(request):
    """Upload CCTV video for processing"""
    try:
        cctv_video = CCTVVideo.objects.create(
            video=request.FILES.get('video'),
            location=request.data.get('location'),
            latitude=request.data.get('latitude'),
            longitude=request.data.get('longitude')
        )
        
        serializer = CCTVVideoSerializer(cctv_video)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def process_detection(request, reference_id):
    """Trigger detection processing for a missing person"""
    try:
        missing_person = MissingPerson.objects.get(reference_id=reference_id)
        
        return Response({
            'success': True,
            'detections_count': 0,
            'message': "AI features coming soon! Basic system is working."
        })
    
    except MissingPerson.DoesNotExist:
        return Response({'error': 'Invalid reference ID'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)