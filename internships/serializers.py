from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import InternshipRequest

User = get_user_model()

class StudentNestedSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'email','student_id', 'faculty']

class InternshipRequestSerializer(serializers.ModelSerializer):
    # Challenge A: Nested read-only student object
    student = StudentNestedSerializer(read_only=True)

    class Meta:
        model = InternshipRequest
        fields = [
            'id', 'student', 'company_name',
            'position', 'start_date', 'end_date', 'status', 'created_at'
        ]
        read_only_fields = ['id', 'student', 'status', 'created_at']

    # Challenge C: Ensure start_date < end_date
    def validate(self, data):
        start_date = data.get('start_date')
        end_date = data.get('end_date')

        # Handle partial updates (PATCH) where only one date might be sent
        if self.instance:
            start_date = start_date or self.instance.start_date
            end_date = end_date or self.instance.end_date

        if start_date and end_date and start_date >= end_date:
            raise serializers.ValidationError({
                'end_date': 'end_date must be strictly later than start_date.'
            })

        return data