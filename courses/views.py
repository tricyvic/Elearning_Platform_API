from django.shortcuts import get_object_or_404
from rest_framework import generics, viewsets, permissions
from rest_framework.exceptions import PermissionDenied

from enrollments.models import Enrollment
from users.permissions import IsInstructor, IsInstructorOwner

from .models import Course, Lesson
from .serializers import CourseSerializer, LessonSerializer


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    filterset_fields = ["category", "instructor"]
    search_fields = ["title", "description"]
    ordering_fields = ["created_at", "price"]

    def get_permissions(self):
        if self.action in ["create", "update", "partial_update"]:
            return [IsInstructor()]
        if self.action in ["destroy"]:
            return [IsInstructorOwner()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        qs = super().get_queryset()
        if not user.is_authenticated:
            return qs.none()
        if hasattr(user, "is_instructor") and user.is_instructor():
            return qs.filter(instructor=user)
        if hasattr(user, "is_student") and user.is_student():
            return qs.filter(is_published=True)
        return qs

    def perform_create(self, serializer):
        serializer.save(instructor=self.request.user)

    def perform_update(self, serializer):
        if serializer.instance.instructor != self.request.user:
            raise PermissionDenied("You can only update your own courses.")
        serializer.save()

    def perform_destroy(self, instance):
        if instance.instructor != self.request.user:
            raise PermissionDenied("You can only delete your own courses.")
        instance.delete()


class LessonListCreateView(generics.ListCreateAPIView):
    serializer_class = LessonSerializer

    def get_serializer_context(self):
        context = super().get_serializer_context()
        try:
            context["course"] = Course.objects.get(pk=self.kwargs.get("course_id"))
        except Course.DoesNotExist:
            context["course"] = None
        return context

    def get_queryset(self):
        course = get_object_or_404(Course, pk=self.kwargs.get("course_id"))
        user = self.request.user
        base_qs = course.lessons.all()
        if hasattr(user, "is_instructor") and user.is_instructor():
            if course.instructor != user:
                raise PermissionDenied("You can only view lessons for your own course.")
            return base_qs
        if hasattr(user, "is_student") and user.is_student():
            if not Enrollment.objects.filter(course=course, student=user).exists():
                raise PermissionDenied("You must be enrolled to view lessons.")
            return base_qs
        return base_qs.none()

    def perform_create(self, serializer):
        course = get_object_or_404(Course, pk=self.kwargs.get("course_id"))
        if course.instructor != self.request.user:
            raise PermissionDenied("Only the course instructor can add lessons.")
        serializer.save(course=course)


class LessonDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Lesson.objects.select_related("course")
    serializer_class = LessonSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        lesson = super().get_object()
        user = self.request.user
        course = lesson.course
        if hasattr(user, "is_instructor") and user.is_instructor():
            if course.instructor != user:
                raise PermissionDenied("You can only access lessons for your own course.")
            return lesson
        if hasattr(user, "is_student") and user.is_student():
            if not Enrollment.objects.filter(course=course, student=user).exists():
                raise PermissionDenied("You must be enrolled to view this lesson.")
            return lesson
        raise PermissionDenied("Not allowed.")

    def perform_update(self, serializer):
        lesson = self.get_object()
        if lesson.course.instructor != self.request.user:
            raise PermissionDenied("Only the instructor can update lessons.")
        serializer.save()

    def perform_destroy(self, instance):
        if instance.course.instructor != self.request.user:
            raise PermissionDenied("Only the instructor can delete lessons.")
        instance.delete()
