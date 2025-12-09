from django.contrib import admin

from .models import Enrollment


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("student", "course", "progress_percentage", "is_completed", "enrolled_at")
    list_filter = ("is_completed", "course")
    search_fields = ("student__username", "course__title")
