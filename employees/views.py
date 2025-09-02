from datetime import date, timedelta
from django.db import models
from django.db.models import Count, Avg, Max, Min, F
from django.http import HttpResponse
from django.shortcuts import render
from rest_framework import viewsets, decorators, response, status
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from drf_spectacular.utils import extend_schema, OpenApiResponse
from drf_spectacular.types import OpenApiTypes

from .models import Department, Employee, Attendance, PerformanceReview, Salary
from .serializers import (
    DepartmentSerializer,
    EmployeeSerializer,
    AttendanceSerializer,
    PerformanceReviewSerializer,
    SalarySerializer,
    ChartDataSerializer,
    AnalyticsSummarySerializer,
)
from .permissions import IsAdminOrReadOnly
from .filters import EmployeeFilter


def health_check(_request):
    from django.http import JsonResponse

    return JsonResponse({"status": "ok"})


def visualization_page(request):
    return render(request, "visualization.html")


@extend_schema(tags=["Departments"], summary="CRUD departments", description="Create, list, retrieve, update and delete departments.")
class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all().order_by("name")
    serializer_class = DepartmentSerializer
    permission_classes = [IsAdminOrReadOnly]


@extend_schema(tags=["Employees"], summary="CRUD employees", description="Create, list, retrieve, update and delete employees. Supports filtering, search, and ordering.")
class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.select_related("department").all()
    serializer_class = EmployeeSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_class = EmployeeFilter
    search_fields = ["first_name", "last_name", "email"]
    ordering_fields = ["first_name", "last_name", "hire_date"]

    @extend_schema(
        operation_id="employees_export_csv",
        summary="Export employees as CSV",
        description="Exports the filtered employee list to a downloadable CSV file.",
        responses={200: OpenApiResponse(response=OpenApiTypes.BINARY, description="CSV file")},
    )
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

    @extend_schema(
        operation_id="employees_analytics_summary",
        summary="Summary analytics",
        description="High-level employee statistics including counts, average salary, and attendance rate.",
        responses={200: AnalyticsSummarySerializer},
    )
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

    @extend_schema(
        operation_id="employees_headcount_by_department",
        summary="Headcount by department",
        description="Returns chart-ready data showing employee headcount per department.",
        responses={200: ChartDataSerializer},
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

    @extend_schema(
        operation_id="employees_salary_distribution",
        summary="Salary distribution",
        description="Returns chart-ready histogram buckets for latest employee salaries.",
        responses={200: ChartDataSerializer},
    )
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


@extend_schema(tags=["Attendance"], summary="CRUD attendance", description="Track employee attendance by date and status. Filterable by employee, status, and date.")
class AttendanceViewSet(viewsets.ModelViewSet):
    queryset = Attendance.objects.select_related("employee").all()
    serializer_class = AttendanceSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ["employee", "status", "date"]


@extend_schema(tags=["Reviews"], summary="CRUD performance reviews", description="Manage performance reviews with date and score fields. Filterable by employee and date.")
class PerformanceReviewViewSet(viewsets.ModelViewSet):
    queryset = PerformanceReview.objects.select_related("employee").all()
    serializer_class = PerformanceReviewSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ["employee", "date"]


@extend_schema(tags=["Salaries"], summary="CRUD salaries", description="Maintain salary history with effective dates. Filterable by employee and effective_date.")
class SalaryViewSet(viewsets.ModelViewSet):
    queryset = Salary.objects.select_related("employee").all()
    serializer_class = SalarySerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ["employee", "effective_date"]
