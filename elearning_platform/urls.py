from django.contrib import admin
from django.urls import path, include

from courses.views import LessonDetailView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("users.urls")),
    path("api/courses/", include("courses.urls")),
    path("api/lessons/<int:pk>/", LessonDetailView.as_view(), name="lesson-detail"),
    path("api/", include("enrollments.urls")),
]
