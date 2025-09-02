from django.views.generic import TemplateView, ListView

from .models import Employee, Department, Project, Attendance, PerformanceReview


class HomeView(TemplateView):
    template_name = "hr/home.html"


class EmployeeListView(ListView):
    model = Employee
    template_name = "hr/employee_list.html"
    context_object_name = "employees"
    paginate_by = 20


class DepartmentListView(ListView):
    model = Department
    template_name = "hr/department_list.html"
    context_object_name = "departments"
    paginate_by = 20


class ProjectListView(ListView):
    model = Project
    template_name = "hr/project_list.html"
    context_object_name = "projects"
    paginate_by = 20


class AttendanceListView(ListView):
    model = Attendance
    template_name = "hr/attendance_list.html"
    context_object_name = "records"
    paginate_by = 20


class PerformanceReviewListView(ListView):
    model = PerformanceReview
    template_name = "hr/performancereview_list.html"
    context_object_name = "reviews"
    paginate_by = 20

