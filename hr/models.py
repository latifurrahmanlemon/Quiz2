from __future__ import annotations

from django.db import models
from django.utils import timezone


class Department(models.Model):
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20, unique=True)
    location = models.CharField(max_length=200, blank=True)
    budget = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    head = models.ForeignKey(
        'Employee', related_name='headed_departments', null=True, blank=True, on_delete=models.SET_NULL
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["code"]

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.code} - {self.name}"


class Employee(models.Model):
    department = models.ForeignKey(Department, related_name='employees', on_delete=models.PROTECT)
    manager = models.ForeignKey('self', related_name='reports', null=True, blank=True, on_delete=models.SET_NULL)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=30, blank=True)
    hire_date = models.DateField(default=timezone.now)
    salary = models.DecimalField(max_digits=10, decimal_places=2)
    date_of_birth = models.DateField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["last_name", "first_name"]),
            models.Index(fields=["email"]),
        ]
        ordering = ["last_name", "first_name"]

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.first_name} {self.last_name}"


class Project(models.Model):
    STATUS_CHOICES = [
        ("PLANNED", "Planned"),
        ("ACTIVE", "Active"),
        ("ON_HOLD", "On Hold"),
        ("COMPLETED", "Completed"),
    ]

    name = models.CharField(max_length=200)
    code = models.CharField(max_length=30, unique=True)
    description = models.TextField(blank=True)
    start_date = models.DateField(default=timezone.now)
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PLANNED")
    budget = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    employees = models.ManyToManyField('Employee', through='EmployeeProject', related_name='projects')

    class Meta:
        ordering = ["-start_date", "code"]

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.code}: {self.name}"


class EmployeeProject(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    project = models.ForeignKey(Project, on_delete=models.CASCADE)
    role = models.CharField(max_length=100)
    allocation_percent = models.PositiveSmallIntegerField(default=100)
    assigned_date = models.DateField(default=timezone.now)
    release_date = models.DateField(null=True, blank=True)

    class Meta:
        unique_together = ("employee", "project")

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.employee} on {self.project} as {self.role}"


class Attendance(models.Model):
    STATUS_CHOICES = [
        ("PRESENT", "Present"),
        ("ABSENT", "Absent"),
        ("LEAVE", "Leave"),
    ]

    employee = models.ForeignKey(Employee, related_name='attendance_records', on_delete=models.CASCADE)
    date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="PRESENT")
    check_in = models.TimeField(null=True, blank=True)
    check_out = models.TimeField(null=True, blank=True)
    hours_worked = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    notes = models.CharField(max_length=255, blank=True)

    class Meta:
        unique_together = ("employee", "date")
        ordering = ["-date"]

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.employee} - {self.date} ({self.status})"


class PerformanceReview(models.Model):
    RATING_CHOICES = [
        ("EXCEEDS", "Exceeds Expectations"),
        ("MEETS", "Meets Expectations"),
        ("BELOW", "Below Expectations"),
    ]

    employee = models.ForeignKey(Employee, related_name='performance_reviews', on_delete=models.CASCADE)
    reviewer = models.ForeignKey(Employee, related_name='given_reviews', on_delete=models.PROTECT)
    period_start = models.DateField()
    period_end = models.DateField()
    review_date = models.DateField(default=timezone.now)
    score = models.DecimalField(max_digits=4, decimal_places=2)
    rating = models.CharField(max_length=10, choices=RATING_CHOICES)
    comments = models.TextField(blank=True)
    goals = models.TextField(blank=True, help_text="Serialized goals or free text")

    class Meta:
        ordering = ["-review_date"]

    def __str__(self) -> str:  # pragma: no cover
        return f"Review of {self.employee} on {self.review_date}"

