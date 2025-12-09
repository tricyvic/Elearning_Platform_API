from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import CourseViewSet, LessonListCreateView, LessonDetailView

router = DefaultRouter()
router.register(r"", CourseViewSet, basename="course")

urlpatterns = [
    path("", include(router.urls)),
    path("<int:course_id>/lessons/", LessonListCreateView.as_view(), name="course-lessons"),
]
