from django.contrib import admin
from .models import Student, MissingPerson, CCTVVideo, Detection, AdminUser


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['student_id', 'name', 'department', 'created_at']
    list_filter = ['department', 'created_at']
    search_fields = ['student_id', 'name', 'department']
    ordering = ['-created_at']


@admin.register(MissingPerson)
class MissingPersonAdmin(admin.ModelAdmin):
    list_display = ['reference_id', 'name', 'department', 'status', 'is_student', 'submitted_at']
    list_filter = ['status', 'is_student', 'is_outsider', 'department', 'submitted_at']
    search_fields = ['reference_id', 'name', 'submitter_email', 'last_seen_location']
    readonly_fields = ['reference_id', 'submitted_at', 'updated_at']
    ordering = ['-submitted_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('reference_id', 'name', 'photo', 'department')
        }),
        ('Details', {
            'fields': ('dress_code', 'last_seen_location', 'is_outsider')
        }),
        ('Verification', {
            'fields': ('is_student', 'matched_student')
        }),
        ('Status', {
            'fields': ('status', 'submitter_email')
        }),
        ('Timestamps', {
            'fields': ('submitted_at', 'updated_at')
        }),
    )


@admin.register(CCTVVideo)
class CCTVVideoAdmin(admin.ModelAdmin):
    list_display = ['location', 'uploaded_at', 'processed']
    list_filter = ['processed', 'uploaded_at']
    search_fields = ['location']
    ordering = ['-uploaded_at']


@admin.register(Detection)
class DetectionAdmin(admin.ModelAdmin):
    list_display = ['missing_person', 'location', 'confidence_score', 'timestamp']
    list_filter = ['timestamp', 'created_at']
    search_fields = ['missing_person__name', 'location']
    ordering = ['-timestamp']
    
    def get_readonly_fields(self, request, obj=None):
        return ['missing_person', 'cctv_video', 'detected_face', 'confidence_score', 
                'frame_number', 'timestamp', 'location', 'latitude', 'longitude', 'created_at']


@admin.register(AdminUser)
class AdminUserAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone']
    search_fields = ['user__username', 'user__email', 'phone']