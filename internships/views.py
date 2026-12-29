from rest_framework import generics, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response

from .models import InternshipRequest, StudentProfile
from .serializers import InternshipRequestSerializer, StudentProfileSerializer

# GET list of requests (with optional ?status= filter) & POST new request
class InternshipRequestListCreateView(generics.ListCreateAPIView):
    serializer_class = InternshipRequestSerializer

    def get_queryset(self):
        queryset = InternshipRequest.objects.all()
        status_param = self.request.query_params.get('status')
        if status_param:
            queryset = queryset.filter(status=status_param.upper())
        return queryset

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)

# GET detail, PUT full update, PATCH partial update, DELETE item
class InternshipRequestDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = InternshipRequest.objects.all()
    serializer_class = InternshipRequestSerializer

class StudentProfileViewSet(viewsets.ModelViewSet):
    queryset = StudentProfile.objects.select_related("user").all()
    serializer_class = StudentProfileSerializer
    permission_classes = [IsAdminUser]


class InternshipRequestViewSet(viewsets.ModelViewSet):
    queryset = InternshipRequest.objects.select_related(
        "student", "student__student_profile"
    ).all()
    serializer_class = InternshipRequestSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = super().get_queryset()
        status_param = self.request.query_params.get("status")
        if status_param:
            queryset = queryset.filter(status=status_param.upper())
        return queryset

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)

    @action(detail=True, methods=["post"], permission_classes=[IsAdminUser])
    def approve(self, request, pk=None):
        internship_request = self.get_object()
        internship_request.status = "APPROVED"
        internship_request.save(update_fields=["status"])

        return Response(
            {
                "message": "Internship request successfully approved.",
                "data": self.get_serializer(internship_request).data,
            },
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAdminUser])
    def reject(self, request, pk=None):
        internship_request = self.get_object()
        internship_request.status = "REJECTED"
        internship_request.save(update_fields=["status"])

        return Response(
            {
                "message": "Internship request rejected.",
                "data": self.get_serializer(internship_request).data,
            },
            status=status.HTTP_200_OK,
        )