from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import EnrollmentViewSet, StudentDashboardView, InstructorDashboardView

router = DefaultRouter()
router.register(r"enrollments", EnrollmentViewSet, basename="enrollment")

urlpatterns = [
    path("", include(router.urls)),
    path("dashboard/student/", StudentDashboardView.as_view(), name="dashboard-student"),
    path("dashboard/instructor/", InstructorDashboardView.as_view(), name="dashboard-instructor"),
]
