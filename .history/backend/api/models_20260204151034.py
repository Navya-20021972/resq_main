from django.db import models
from django.contrib.auth.models import User
import uuid

class Student(models.Model):
    """Student database for verification"""
    student_id = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    department = models.CharField(max_length=100)
    photo = models.ImageField(upload_to='students/')
    face_encoding = models.BinaryField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} - {self.student_id}"
    
    class Meta:
        ordering = ['-created_at']


class MissingPerson(models.Model):
    """Missing person reports"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('found', 'Found'),
    ]
    
    reference_id = models.CharField(max_length=50, unique=True, default=uuid.uuid4)
    name = models.CharField(max_length=200)
    photo = models.ImageField(upload_to='missing_persons/')
    dress_code = models.TextField()
    department = models.CharField(max_length=100)
    is_outsider = models.BooleanField(default=False)
    last_seen_location = models.CharField(max_length=500)
    submitter_email = models.EmailField()
    face_encoding = models.BinaryField(null=True, blank=True)
    
    is_student = models.BooleanField(null=True, blank=True)
    matched_student = models.ForeignKey(Student, on_delete=models.SET_NULL, null=True, blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} - {self.reference_id}"
    
    class Meta:
        ordering = ['-submitted_at']


class CCTVVideo(models.Model):
    """CCTV Videos for processing"""
    video = models.FileField(upload_to='cctv_videos/')
    location = models.CharField(max_length=500)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    processed = models.BooleanField(default=False)
    
    def __str__(self):
        return f"CCTV - {self.location} - {self.uploaded_at.strftime('%Y-%m-%d %H:%M')}"
    
    class Meta:
        ordering = ['-uploaded_at']


class Detection(models.Model):
    """Face detection results from CCTV"""
    missing_person = models.ForeignKey(MissingPerson, on_delete=models.CASCADE, related_name='detections')
    cctv_video = models.ForeignKey(CCTVVideo, on_delete=models.CASCADE)
    detected_face = models.ImageField(upload_to='detected_faces/')
    confidence_score = models.FloatField()
    frame_number = models.IntegerField()
    timestamp = models.DateTimeField()
    location = models.CharField(max_length=500)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Detection - {self.missing_person.name} at {self.location}"
    
    class Meta:
        ordering = ['-timestamp']


class AdminUser(models.Model):
    """Admin authentication"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15, blank=True)
    
    def __str__(self):
        return self.user.username~