import uuid
from django.db import models
from django.contrib.auth.models import User


# -----------------------------
# 1. STUDENT MASTER DATABASE
# -----------------------------
class Student(models.Model):
    student_id = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    photo = models.ImageField(upload_to='students/')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student_id} - {self.name}"


# -----------------------------
# 2. MISSING PERSON (USER SIDE)
# -----------------------------
class MissingPerson(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('PROCESSING', 'Processing'),
        ('FOUND', 'Found'),
        ('NOT_FOUND', 'Not Found'),
    ]

    reference_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    name = models.CharField(max_length=100)
    department = models.CharField(max_length=100, blank=True)
    dress_code = models.CharField(max_length=200)
    last_seen_location = models.CharField(max_length=200)

    is_outsider = models.BooleanField(default=False)
    is_student = models.BooleanField(default=False)

    photo = models.ImageField(upload_to='missing_persons/')

    submitter_email = models.EmailField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING'
    )

    matched_student = models.ForeignKey(
        Student,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.reference_id})"


# -----------------------------
# 3. CCTV VIDEO DATABASE
# -----------------------------
class CCTVVideo(models.Model):
    location = models.CharField(max_length=200)
    video = models.FileField(upload_to='cctv_videos/')
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    uploaded_at = models.DateTimeField(auto_now_add=True)
    processed = models.BooleanField(default=False)

    def __str__(self):
        return f"CCTV @ {self.location}"


# -----------------------------
# 4. DETECTION RESULTS
# -----------------------------
class Detection(models.Model):
    missing_person = models.ForeignKey(
        MissingPerson,
        on_delete=models.CASCADE,
        related_name='detections'
    )

    cctv_video = models.ForeignKey(
        CCTVVideo,
        on_delete=models.CASCADE
    )

    detected_face = models.ImageField(upload_to='detected_faces/')
    confidence_score = models.FloatField()

    frame_number = models.IntegerField()
    timestamp = models.DateTimeField()

    location = models.CharField(max_length=200)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Detection {self.confidence_score}%"


# -----------------------------
# 5. ADMIN PROFILE (OPTIONAL)
# -----------------------------
class AdminUser(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15, blank=True)

    def __str__(self):
        return self.user.username
