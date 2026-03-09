import uuid
from django.db import models

class MissingPerson(models.Model):
    reference_id = models.UUIDField(default=uuid.uuid4, unique=True)
    name = models.CharField(max_length=100)
    photo = models.ImageField(upload_to='missing/')
    dress_code = models.CharField(max_length=200)
    department = models.CharField(max_length=100, blank=True)
    outsider = models.BooleanField(default=False)
    last_seen_location = models.CharField(max_length=255)
    reporter_email = models.EmailField()
    status = models.CharField(max_length=50, default="Submitted")
    created_at = models.DateTimeField(auto_now_add=True)

class Student(models.Model):
    name = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    photo = models.ImageField(upload_to='students/')

class CCTVVideo(models.Model):
    video = models.FileField(upload_to='cctv/')
    location = models.CharField(max_length=255)
