from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Course, Lesson

User = get_user_model()


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = [
            "id",
            "course",
            "title",
            "content",
            "order",
            "duration_minutes",
            "video_url",
            "created_at",
        ]
        read_only_fields = ["id", "course", "created_at"]

    def validate(self, attrs):
        request = self.context.get("request")
        course = self.context.get("course")
        if request and course and request.user != course.instructor:
            raise serializers.ValidationError("You can only manage lessons for your own course.")
        return attrs


class CourseSerializer(serializers.ModelSerializer):
    lessons = LessonSerializer(many=True, read_only=True)
    instructor = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Course
        fields = [
            "id",
            "title",
            "description",
            "instructor",
            "category",
            "price",
            "duration_hours",
            "is_published",
            "created_at",
            "updated_at",
            "thumbnail",
            "lessons",
        ]
        read_only_fields = ["id", "created_at", "updated_at", "instructor"]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get("request")
        user = getattr(request, "user", None)
        if user and hasattr(user, "is_student") and user.is_student():
            data.pop("is_published", None)
        return data

    def validate(self, attrs):
        request = self.context.get("request")
        if request and request.method == "POST":
            # instructor is set in the view's perform_create
            pass
        return attrs
