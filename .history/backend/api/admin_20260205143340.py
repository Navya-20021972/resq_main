from django.contrib import admin
from .models import MissingPerson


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

    list_filter = ("status", "department", "is_outsider", "created_at")
    search_fields = ("name", "reference_id", "email")
    readonly_fields = ("reference_id", "created_at")
