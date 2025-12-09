from django.utils import timezone
from rest_framework import serializers

from courses.models import Course
from .models import Enrollment


class CourseMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ["id", "title", "instructor", "category", "price", "is_published"]
        read_only_fields = fields


class EnrollmentSerializer(serializers.ModelSerializer):
    course = CourseMiniSerializer(read_only=True)
    course_id = serializers.PrimaryKeyRelatedField(queryset=Course.objects.filter(is_published=True), source="course", write_only=True)

    class Meta:
        model = Enrollment
        fields = [
            "id",
            "student",
            "course",
            "course_id",
            "enrolled_at",
            "progress_percentage",
            "is_completed",
            "completed_at",
        ]
        read_only_fields = ["id", "student", "enrolled_at", "completed_at", "course", "is_completed"]

    def validate(self, attrs):
        request = self.context.get("request")
        user = getattr(request, "user", None)
        course = attrs.get("course") or getattr(self.instance, "course", None)
        if request and (not user or not user.is_authenticated):
            raise serializers.ValidationError("Authentication required.")
        if request and hasattr(user, "is_student") and not user.is_student():
            raise serializers.ValidationError("Only students can enroll in courses.")
        if course and Enrollment.objects.filter(student=user, course=course).exclude(pk=getattr(self.instance, "pk", None)).exists():
            raise serializers.ValidationError("You are already enrolled in this course.")
        if course and not course.is_published:
            raise serializers.ValidationError("Cannot enroll in an unpublished course.")
        return attrs

    def create(self, validated_data):
        user = self.context["request"].user
        course = validated_data["course"]
        return Enrollment.objects.create(student=user, course=course)

    def update(self, instance, validated_data):
        progress = validated_data.get("progress_percentage", instance.progress_percentage)
        instance.progress_percentage = progress
        if progress >= 100:
            instance.is_completed = True
            instance.completed_at = timezone.now()
        instance.save()
        return instance
