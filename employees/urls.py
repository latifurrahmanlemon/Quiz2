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
router.register(r"departments", DepartmentViewSet)
router.register(r"employees", EmployeeViewSet)
router.register(r"attendance", AttendanceViewSet)
router.register(r"reviews", PerformanceReviewViewSet)
router.register(r"salaries", SalaryViewSet)


urlpatterns = [
    path("", include(router.urls)),
]

