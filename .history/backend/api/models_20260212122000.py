import uuid
from django.db import models
from django.contrib.auth import get_user_model

class Student(models.Model):
    student_id = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    photo = models.ImageField(upload_to="students/")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class MissingPerson(models.Model):
    reference_id = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        unique=True
    )

    name = models.CharField(max_length=100)
    department = models.CharField(max_length=100, blank=True)  # Added blank=True
    dress_code = models.CharField(max_length=200)
    last_seen_location = models.CharField(max_length=200)

    is_outsider = models.BooleanField(default=False)
    photo = models.ImageField(upload_to="missing_persons/")

    email = models.EmailField()
    status = models.CharField(
        max_length=50,
        default="Pending Investigation"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.reference_id}"

class CCTVVideo(models.Model):
    location = models.CharField(max_length=200)
    video = models.FileField(upload_to='cctv_videos/')
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    missing_person = models.ForeignKey(
        "MissingPerson",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Select missing person to detect"
    )

    uploaded_at = models.DateTimeField(auto_now_add=True)
    processed = models.BooleanField(default=False)

    def __str__(self):
        return f"CCTV @ {self.location}"

    
# -----------------------------
# 4. DETECTION RESULTS
# -----------------------------
import os
from django.conf import settings


def recognize_face(missing_person, detection):
    """
    Compare detected face with missing person's reference image
    """

    # 🚨 Import INSIDE function (VERY IMPORTANT)
    from deepface import DeepFace

    reference_image = missing_person.photo.path
    detected_face = os.path.join(
        settings.MEDIA_ROOT,
        detection.detected_face.name
    )

    if not os.path.exists(reference_image) or not os.path.exists(detected_face):
        return None

    try:
        result = DeepFace.verify(
            img1_path=reference_image,
            img2_path=detected_face,
            model_name="ArcFace",     # Best for CCTV
            detector_backend="retinaface",
            enforce_detection=False
        )

        confidence = (1 - result["distance"]) * 100

        return {
            "verified": result["verified"],
            "confidence": round(confidence, 2)
        }

    except Exception as e:
        return {
            "verified": False,
            "confidence": 0,
            "error": str(e)
        }

# -----------------------------
# 5. ADMIN PROFILE (OPTIONAL)
# -----------------------------
User = get_user_model()

class AdminUser(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15, blank=True)

    def __str__(self):
        return self.user.username