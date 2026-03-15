import uuid
from django.db import models
from django.contrib.auth import get_user_model


# ─────────────────────────────────────────────
# 1. STUDENT
# ─────────────────────────────────────────────
class Student(models.Model):
    student_id = models.CharField(max_length=50, unique=True)
    full_name  = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    photo      = models.ImageField(upload_to="students/")

    def __str__(self):
        return self.full_name


# ─────────────────────────────────────────────
# 2. MISSING PERSON
# ─────────────────────────────────────────────
class MissingPerson(models.Model):
    STATUS_CHOICES = [
        ("Pending Investigation", "Pending Investigation"),
        ("Processing",            "Processing"),
        ("Detected",              "Detected"),
        ("Completed",             "Completed"),
    ]

    reference_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

    # Basic info
    name       = models.CharField(max_length=100)
    student_id = models.CharField(max_length=50, blank=True, null=True)
    department = models.CharField(max_length=100, blank=True)
    dress_code = models.CharField(max_length=200)
    is_outsider = models.BooleanField(default=False)
    photo      = models.ImageField(upload_to="missing_persons/", blank=True, null=True)
    email      = models.EmailField()

    # Last seen — human-readable name + location ID from dropdown
    last_seen_location    = models.CharField(max_length=200)
    last_seen_location_id = models.CharField(
        max_length=100, blank=True, null=True,
        help_text="Location key from frontend dropdown e.g. 'rb_lawn', 'canteen'"
    )
    latitude  = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    # Status tracking
    status = models.CharField(
        max_length=50, choices=STATUS_CHOICES, default="Pending Investigation"
    )

    # Found details (populated when status → Detected)
    found_location    = models.CharField(max_length=200, blank=True, null=True)
    found_location_id = models.CharField(max_length=100, blank=True, null=True)
    found_at          = models.DateTimeField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} — {self.status} ({self.reference_id})"

    class Meta:
        ordering = ["-created_at"]


# ─────────────────────────────────────────────
# 3. CCTV VIDEO
# ─────────────────────────────────────────────
class CCTVVideo(models.Model):
    location  = models.CharField(max_length=200)
    video     = models.FileField(upload_to="cctv_videos/")
    latitude  = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    # Optional: link to a specific missing person for targeted detection
    missing_person = models.ForeignKey(
        "MissingPerson",
        on_delete=models.SET_NULL,
        null=True, blank=True,
        help_text="Select missing person to detect"
    )

    uploaded_at = models.DateTimeField(auto_now_add=True)
    processed   = models.BooleanField(default=False)

    def __str__(self):
        return f"CCTV @ {self.location}"


# ─────────────────────────────────────────────
# 4. DETECTION RESULTS
# ─────────────────────────────────────────────
class Detection(models.Model):
    missing_person = models.ForeignKey(
        MissingPerson, on_delete=models.CASCADE, related_name="detections"
    )
    cctv_video = models.ForeignKey(
        CCTVVideo, on_delete=models.CASCADE
    )

    detected_face    = models.ImageField(upload_to="detected_faces/", blank=True, null=True)
    confidence_score = models.FloatField(default=0)
    is_match         = models.BooleanField(default=False)
    frame_number     = models.IntegerField(default=0)
    timestamp        = models.DateTimeField()

    location  = models.CharField(max_length=200, blank=True, null=True)
    latitude  = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Detection {self.id} — {self.confidence_score}% match"


# ─────────────────────────────────────────────
# 5. ADMIN PROFILE (OPTIONAL)
# ─────────────────────────────────────────────
User = get_user_model()

class AdminUser(models.Model):
    user  = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15, blank=True)

    def __str__(self):
        return self.user.username