from rest_framework import serializers
from .models import MissingPerson, Student, CCTVVideo, Detection
from rest_framework import serializers
from .models import MissingPerson

class MissingPersonSerializer(serializers.ModelSerializer):
    class Meta:
        model = MissingPerson
        fields = "__all__"
        read_only_fields = ["reference_id", "status", "created_at"]


class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = ['id', 'student_id', 'name', 'department', 'photo', 'created_at']
        read_only_fields = ['id', 'created_at']


class MissingPersonSerializer(serializers.ModelSerializer):
    matched_student = StudentSerializer(read_only=True)
    
    class Meta:
        model = MissingPerson
        fields = [
            'id', 'reference_id', 'name', 'photo', 'dress_code', 
            'department', 'is_outsider', 'last_seen_location', 
            'submitter_email', 'is_student', 'matched_student', 
            'status', 'submitted_at', 'updated_at'
        ]
        read_only_fields = ['id', 'reference_id', 'is_student', 'matched_student', 'status', 'submitted_at', 'updated_at']


class CCTVVideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = CCTVVideo
        fields = ['id', 'video', 'location', 'latitude', 'longitude', 'uploaded_at', 'processed']
        read_only_fields = ['id', 'uploaded_at', 'processed']


class DetectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Detection
        fields = [
            'id', 'missing_person', 'cctv_video', 'detected_face', 
            'confidence_score', 'frame_number', 'timestamp', 
            'location', 'latitude', 'longitude', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']