from django.contrib import admin
from .models import Student, MissingPerson, CCTVVideo, Detection, AdminUser
from django.contrib.auth.models import User

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'name', 'department', 'created_at')
    search_fields = ('student_id', 'name', 'department')

@admin.register(CCTVVideo)
class CCTVVideoAdmin(admin.ModelAdmin):
    list_display = ('location', 'uploaded_at', 'processed')

@admin.register(Detection)
class DetectionAdmin(admin.ModelAdmin):
    list_display = ('missing_person', 'location', 'confidence_score', 'timestamp')
    readonly_fields = (
        'missing_person',
        'cctv_video',
        'detected_face',
        'confidence_score',
        'frame_number',
        'timestamp',
        'location',
        'latitude',
        'longitude',
        'created_at'
    )


@admin.register(AdminUser)
class AdminUserAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone') 
@admin.register(MissingPerson)
class MissingPersonAdmin(admin.ModelAdmin):
    list_display = (
        "reference_id",
        "name",
        "department",
        "status",
        "email",
        "created_at",
    )

    list_filter = (
        "status",
        "department",
        "is_outsider",
        "created_at",
    )

    search_fields = (
        "reference_id",
        "name",
        "email",
        "last_seen_location",
    )

    readonly_fields = (
        "reference_id",
        "created_at",
    )

    ordering = ("-created_at",)
