from employees.models import Department, Employee


def test_department_and_employee_str(db):
    d = Department.objects.create(name="Engineering")
    e = Employee.objects.create(first_name="Ada", last_name="Lovelace", email="ada@example.com", department=d)
    assert str(d) == "Engineering"
    assert str(e) == "Ada Lovelace"

