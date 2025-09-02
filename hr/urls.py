from django.urls import path

from . import views

app_name = "hr"

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("employees/", views.EmployeeListView.as_view(), name="employee_list"),
    path("departments/", views.DepartmentListView.as_view(), name="department_list"),
    path("projects/", views.ProjectListView.as_view(), name="project_list"),
    path("attendance/", views.AttendanceListView.as_view(), name="attendance_list"),
    path("reviews/", views.PerformanceReviewListView.as_view(), name="review_list"),
]

