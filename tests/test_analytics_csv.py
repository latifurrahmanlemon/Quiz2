import pytest
from django.utils import timezone
from employees.models import Department, Employee, Salary


@pytest.mark.django_db
def test_analytics_endpoints(api_client):
    # No data still returns valid shapes
    r = api_client.get("/api/v1/employees/analytics_summary/")
    assert r.status_code == 200
    data = r.json()
    assert set(["total_employees", "total_departments", "avg_salary", "attendance_rate_30d"]).issubset(data.keys())

    r = api_client.get("/api/v1/employees/headcount_by_department/")
    assert r.status_code == 200
    data = r.json()
    assert "labels" in data and "datasets" in data

    r = api_client.get("/api/v1/employees/salary_distribution/")
    assert r.status_code == 200
    data = r.json()
    assert "labels" in data and "datasets" in data


@pytest.mark.django_db
def test_employees_export_csv(api_client):
    d = Department.objects.create(name="Engineering")
    e = Employee.objects.create(first_name="Ada", last_name="Lovelace", email="ada@example.com", department=d)
    Salary.objects.create(employee=e, amount=100000, effective_date=timezone.now().date())

    r = api_client.get("/api/v1/employees/export_csv/")
    assert r.status_code == 200
    assert r["Content-Type"].startswith("text/csv")
    body = r.content.decode()
    assert "first_name" in body and "Ada" in body

