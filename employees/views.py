from datetime import date, timedelta
from django.db import models
from django.db.models import Count, Avg, Max, Min, F
from django.http import HttpResponse
from rest_framework import viewsets, decorators, response, status
from rest_framework.permissions import IsAuthenticatedOrReadOnly

from .models import Department, Employee, Attendance, PerformanceReview, Salary
from .serializers import (
    DepartmentSerializer,
    EmployeeSerializer,
    AttendanceSerializer,
    PerformanceReviewSerializer,
    SalarySerializer,
)
from .permissions import IsAdminOrReadOnly
from .filters import EmployeeFilter


def health_check(_request):
    from django.http import JsonResponse

    return JsonResponse({"status": "ok"})


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all().order_by("name")
    serializer_class = DepartmentSerializer
    permission_classes = [IsAdminOrReadOnly]


class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.select_related("department").all()
    serializer_class = EmployeeSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_class = EmployeeFilter
    search_fields = ["first_name", "last_name", "email"]
    ordering_fields = ["first_name", "last_name", "hire_date"]

    @decorators.action(detail=False, methods=["get"], permission_classes=[IsAuthenticatedOrReadOnly])
    def export_csv(self, request):
        qs = self.filter_queryset(self.get_queryset())
        header = ["id", "first_name", "last_name", "email", "title", "department", "hire_date", "is_active"]
        resp = HttpResponse(content_type="text/csv")
        resp["Content-Disposition"] = 'attachment; filename="employees.csv"'
        resp.write(",".join(header) + "\n")
        for e in qs.iterator():
            row = [
                str(e.id),
                e.first_name,
                e.last_name,
                e.email,
                (e.title or ""),
                (e.department.name if e.department else ""),
                (e.hire_date.isoformat() if e.hire_date else ""),
                str(e.is_active),
            ]
            resp.write(",".join(r.replace(",", " ") for r in row) + "\n")
        return resp

    @decorators.action(detail=False, methods=["get"], permission_classes=[IsAuthenticatedOrReadOnly])
    def analytics_summary(self, request):
        total_employees = Employee.objects.count()
        total_departments = Department.objects.count()
        avg_salary = (
            Salary.objects.values("employee")
            .order_by("employee")
            .annotate(latest=Max("effective_date"))
            .filter(effective_date=F("latest"))
            .aggregate(avg=Avg("amount"))
            .get("avg")
        )
        # Attendance rate: present / total for last 30 days
        from django.utils import timezone

        today = timezone.now().date()
        last_30 = Attendance.objects.filter(date__gte=today - timedelta(days=30))
        present = last_30.filter(status=Attendance.PRESENT).count()
        total_att = last_30.count() or 1
        attendance_rate = present / total_att
        return response.Response(
            {
                "total_employees": total_employees,
                "total_departments": total_departments,
                "avg_salary": float(avg_salary) if avg_salary is not None else None,
                "attendance_rate_30d": attendance_rate,
            }
        )

    @decorators.action(detail=False, methods=["get"], permission_classes=[IsAuthenticatedOrReadOnly])
    def headcount_by_department(self, request):
        data = (
            Employee.objects.values("department__name")
            .annotate(count=Count("id"))
            .order_by("department__name")
        )
        labels = [d["department__name"] or "Unassigned" for d in data]
        values = [d["count"] for d in data]
        return response.Response({"labels": labels, "datasets": [{"label": "Headcount", "data": values}]})

    @decorators.action(detail=False, methods=["get"], permission_classes=[IsAuthenticatedOrReadOnly])
    def salary_distribution(self, request):
        # Simple distribution by buckets
        buckets = [(0, 50000), (50000, 100000), (100000, 150000), (150000, 200000), (200000, 1000000000)]
        labels = [f"{a/1000:.0f}k-{b/1000:.0f}k" if b < 1_000_000_000 else f"{a/1000:.0f}k+" for a, b in buckets]

        # latest salary per employee
        latest_dates = (
            Salary.objects.values("employee").annotate(latest=Max("effective_date"))
        )
        latest_qs = Salary.objects.filter(
            effective_date__in=latest_dates.values("latest"), employee__in=latest_dates.values("employee")
        )
        amounts = list(latest_qs.values_list("amount", flat=True))
        counts = []
        for a, b in buckets:
            counts.append(sum(1 for x in amounts if a <= float(x) < b))
        return response.Response({"labels": labels, "datasets": [{"label": "Salaries", "data": counts}]})


class AttendanceViewSet(viewsets.ModelViewSet):
    queryset = Attendance.objects.select_related("employee").all()
    serializer_class = AttendanceSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ["employee", "status", "date"]


class PerformanceReviewViewSet(viewsets.ModelViewSet):
    queryset = PerformanceReview.objects.select_related("employee").all()
    serializer_class = PerformanceReviewSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ["employee", "date"]


class SalaryViewSet(viewsets.ModelViewSet):
    queryset = Salary.objects.select_related("employee").all()
    serializer_class = SalarySerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ["employee", "effective_date"]
