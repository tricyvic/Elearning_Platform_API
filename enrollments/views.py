from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.exceptions import PermissionDenied

from courses.models import Course
from users.permissions import IsStudent
from .models import Enrollment
from .serializers import EnrollmentSerializer


class EnrollmentViewSet(viewsets.ModelViewSet):
    serializer_class = EnrollmentSerializer
    queryset = Enrollment.objects.select_related("course", "student")
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if hasattr(user, "is_student") and user.is_student():
            return self.queryset.filter(student=user)
        if hasattr(user, "is_instructor") and user.is_instructor():
            return self.queryset.filter(course__instructor=user)
        return self.queryset.none()

    def perform_create(self, serializer):
        user = self.request.user
        if not hasattr(user, "is_student") or not user.is_student():
            raise PermissionDenied("Only students can enroll in courses.")
        serializer.save()

    def update(self, request, *args, **kwargs):
        enrollment = self.get_object()
        if not (hasattr(request.user, "is_student") and request.user.is_student() and enrollment.student == request.user):
            raise PermissionDenied("Only the owning student can update progress.")
        return super().update(request, *args, **kwargs)

    def partial_update(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        enrollment = self.get_object()
        if not (hasattr(request.user, "is_student") and request.user.is_student() and enrollment.student == request.user):
            raise PermissionDenied("Only the owning student can unenroll.")
        return super().destroy(request, *args, **kwargs)


class StudentDashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsStudent]

    def get(self, request, *args, **kwargs):
        enrollments = Enrollment.objects.select_related("course").filter(student=request.user)
        data = [
            {
                "course_id": e.course.id,
                "course_title": e.course.title,
                "progress_percentage": e.progress_percentage,
                "is_completed": e.is_completed,
            }
            for e in enrollments
        ]
        return Response({"enrollments": data})


class InstructorDashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, *args, **kwargs):
        user = request.user
        if not hasattr(user, "is_instructor") or not user.is_instructor():
            raise PermissionDenied("Only instructors can access this dashboard.")
        courses = Course.objects.filter(instructor=user)
        payload = []
        for course in courses:
            enroll_count = course.enrollments.count()
            payload.append(
                {
                    "course_id": course.id,
                    "course_title": course.title,
                    "enrollments": enroll_count,
                }
            )
        return Response({"courses": payload})
