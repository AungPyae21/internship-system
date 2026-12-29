from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import InternshipRequestViewSet, StudentProfileViewSet


router = DefaultRouter()
router.register("students", StudentProfileViewSet, basename="student")
router.register("requests", InternshipRequestViewSet, basename="internship-request")

urlpatterns = [
    path("api/v1/", include(router.urls)),
]