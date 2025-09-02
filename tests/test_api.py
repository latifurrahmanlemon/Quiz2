import pytest
from employees.models import Department, Employee


@pytest.mark.django_db
def test_department_crud(api_client, staff_user):
    # Create
    api_client.force_authenticate(user=staff_user)
    resp = api_client.post("/api/v1/departments/", {"name": "HR", "description": "People ops"}, format="json")
    assert resp.status_code == 201
    dept_id = resp.data["id"]

    # List
    resp = api_client.get("/api/v1/departments/")
    assert resp.status_code == 200
    assert any(d["id"] == dept_id for d in resp.data["results"]) or any(d["id"] == dept_id for d in resp.data)


@pytest.mark.django_db
def test_employee_filtering(api_client):
    d1 = Department.objects.create(name="Engineering")
    d2 = Department.objects.create(name="HR")
    Employee.objects.create(first_name="Ada", last_name="Lovelace", email="ada@example.com", department=d1)
    Employee.objects.create(first_name="Alan", last_name="Turing", email="alan@example.com", department=d2)

    resp = api_client.get(f"/api/v1/employees/?department={d1.id}")
    assert resp.status_code == 200
    data = resp.json()
    if isinstance(data, dict) and "results" in data:
        data = data["results"]
    assert len(data) == 1
    assert data[0]["last_name"] == "Lovelace"

