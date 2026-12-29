from decimal import Decimal

from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import InternshipRequest, StudentProfile


User = get_user_model()

class StudentNestedSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["username", "email", "student_id", "faculty"]


class StudentProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="user.get_full_name", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = StudentProfile
        fields = ["id", "user", "student_id", "full_name", "email", "gpa", "major"]

    def validate_gpa(self, value):
        if value < Decimal("2.00"):
            raise serializers.ValidationError(
                "GPA must be at least 2.00 to apply for an internship."
            )
        return value


class InternshipRequestSerializer(serializers.ModelSerializer):
    student = StudentNestedSerializer(read_only=True)
    student_detail = StudentProfileSerializer(
        source="student.student_profile",
        read_only=True,
    )

    class Meta:
        model = InternshipRequest
        fields = [
            "id",
            "student",
            "student_detail",
            "company_name",
            "position",
            "start_date",
            "end_date",
            "status",
            "created_at",
        ]
        read_only_fields = ["id", "student", "status", "created_at"]

    def validate(self, data):
        start_date = data.get("start_date")
        end_date = data.get("end_date")

        # For PATCH, use the saved date when only one date is supplied.
        if self.instance:
            start_date = start_date or self.instance.start_date
            end_date = end_date or self.instance.end_date

        if start_date and end_date and end_date <= start_date:
            raise serializers.ValidationError(
                {"end_date": "End date must be strictly after the start date."}
            )

        return data