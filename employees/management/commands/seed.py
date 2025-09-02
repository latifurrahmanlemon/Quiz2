from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from random import randint, choice

from employees.models import Department, Employee, Attendance, PerformanceReview, Salary


class Command(BaseCommand):
    help = "Seed database with departments, employees, attendance, reviews, salaries"

    def add_arguments(self, parser):
        parser.add_argument("--employees", type=int, default=50)
        parser.add_argument("--departments", type=int, default=5)
        parser.add_argument("--create-superuser", action="store_true")

    def handle(self, *args, **opts):
        try:
            from faker import Faker
        except Exception:
            self.stdout.write(self.style.WARNING("Faker not installed; using minimal random data."))
            Faker = None

        fake = Faker() if Faker else None

        # Departments
        depts = []
        for i in range(opts["departments"]):
            name = (fake.company() if fake else f"Dept {i+1}")[:100]
            d, _ = Department.objects.get_or_create(name=name)
            depts.append(d)
        if not depts:
            depts.append(Department.objects.create(name="General"))

        # Employees
        employees = []
        for i in range(opts["employees"]):
            first = fake.first_name() if fake else f"First{i+1}"
            last = fake.last_name() if fake else f"Last{i+1}"
            email = (fake.unique.email() if fake else f"user{i+1}@example.com").lower()
            e = Employee.objects.create(
                first_name=first,
                last_name=last,
                email=email,
                title=(fake.job() if fake else "Engineer"),
                department=choice(depts),
                hire_date=(fake.date_between(start_date="-3y", end_date="today") if fake else timezone.now().date()),
                is_active=True,
            )
            employees.append(e)

        # Salaries (1-3 per employee)
        for e in employees:
            base = randint(50_000, 150_000)
            for j in range(randint(1, 3)):
                Salary.objects.create(
                    employee=e,
                    amount=base + j * randint(1000, 5000),
                    effective_date=(fake.date_between(start_date="-3y", end_date="today") if fake else timezone.now().date()),
                )

        # Attendance (last 60 days sparse)
        for e in employees:
            for _ in range(60):
                if randint(0, 100) < 60:  # 60% of days recorded
                    day = timezone.now().date() - timezone.timedelta(days=randint(0, 60))
                    Attendance.objects.get_or_create(
                        employee=e,
                        date=day,
                        defaults={"status": (Attendance.PRESENT if randint(0, 100) > 10 else Attendance.ABSENT)},
                    )

        # Reviews (0-2 per employee)
        for e in employees:
            for _ in range(randint(0, 2)):
                PerformanceReview.objects.create(
                    employee=e,
                    date=(fake.date_between(start_date="-2y", end_date="today") if fake else timezone.now().date()),
                    score=randint(50, 100),
                    notes=(fake.sentence(nb_words=10) if fake else ""),
                )

        if opts["create-superuser"]:
            User = get_user_model()
            if not User.objects.filter(username="admin").exists():
                User.objects.create_superuser("admin", "admin@example.com", "admin")
                self.stdout.write(self.style.SUCCESS("Created superuser admin/admin"))

        self.stdout.write(self.style.SUCCESS("Seeding complete."))

