from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    DepartmentViewSet,
    EmployeeViewSet,
    AttendanceViewSet,
    PerformanceReviewViewSet,
    SalaryViewSet,
)


router = DefaultRouter()
router.register(r"departments", DepartmentViewSet, basename="departments")
router.register(r"employees", EmployeeViewSet, basename="employees")
router.register(r"attendance", AttendanceViewSet, basename="attendance")
router.register(r"reviews", PerformanceReviewViewSet, basename="reviews")
router.register(r"salaries", SalaryViewSet, basename="salaries")


urlpatterns = [
    path("", include(router.urls)),
]
