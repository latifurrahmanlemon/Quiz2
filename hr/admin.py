from django.contrib import admin
from . import models


@admin.register(models.Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "location", "budget", "head")
    search_fields = ("code", "name", "location")


@admin.register(models.Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "first_name",
        "last_name",
        "email",
        "department",
        "manager",
        "hire_date",
        "salary",
    )
    list_filter = ("department",)
    search_fields = ("first_name", "last_name", "email")


class EmployeeProjectInline(admin.TabularInline):
    model = models.EmployeeProject
    extra = 0


@admin.register(models.Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "status", "start_date", "end_date", "budget")
    inlines = [EmployeeProjectInline]


@admin.register(models.Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("employee", "date", "status", "check_in", "check_out", "hours_worked")
    list_filter = ("status", "date")


@admin.register(models.PerformanceReview)
class PerformanceReviewAdmin(admin.ModelAdmin):
    list_display = (
        "employee",
        "reviewer",
        "review_date",
        "period_start",
        "period_end",
        "score",
        "rating",
    )
    list_filter = ("rating",)
    search_fields = ("employee__first_name", "employee__last_name", "reviewer__first_name", "reviewer__last_name")

