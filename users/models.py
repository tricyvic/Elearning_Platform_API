from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    class UserType(models.TextChoices):
        INSTRUCTOR = "instructor", "Instructor"
        STUDENT = "student", "Student"

    user_type = models.CharField(max_length=20, choices=UserType.choices)
    bio = models.TextField(blank=True)
    profile_picture = models.URLField(blank=True)

    def is_instructor(self) -> bool:
        return self.user_type == self.UserType.INSTRUCTOR

    def is_student(self) -> bool:
        return self.user_type == self.UserType.STUDENT

    def __str__(self) -> str:
        return f"{self.username} ({self.user_type})"
