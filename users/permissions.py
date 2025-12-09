from rest_framework.permissions import BasePermission


class IsInstructor(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and getattr(user, "is_instructor", lambda: False)())


class IsStudent(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and getattr(user, "is_student", lambda: False)())


class IsInstructorOwner(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and getattr(user, "is_instructor", lambda: False)())

    def has_object_permission(self, request, view, obj):
        user = request.user
        return bool(user and user.is_authenticated and getattr(user, "is_instructor", lambda: False)() and getattr(obj, "instructor", None) == user)


class IsEnrolledStudent(BasePermission):
    def has_object_permission(self, request, view, obj):
        user = request.user
        if not (user and user.is_authenticated and getattr(user, "is_student", lambda: False)()):
            return False
        course = getattr(obj, "course", None)
        if course is None:
            return False
        try:
            from enrollments.models import Enrollment
        except Exception:
            return False
        return Enrollment.objects.filter(course=course, student=user).exists()
