from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "first_name", "last_name", "user_type", "bio", "profile_picture", "date_joined"]
        read_only_fields = ["id", "date_joined", "user_type"]


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)
    password_confirm = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "first_name",
            "last_name",
            "user_type",
            "bio",
            "profile_picture",
            "password",
            "password_confirm",
        ]

    def validate_user_type(self, value):
        valid = [choice[0] for choice in User.UserType.choices]
        if value not in valid:
            raise serializers.ValidationError("user_type must be 'instructor' or 'student'.")
        return value

    def validate(self, attrs):
        if attrs.get("password") != attrs.pop("password_confirm", None):
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})
        validate_password(attrs.get("password"))
        return attrs

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user
