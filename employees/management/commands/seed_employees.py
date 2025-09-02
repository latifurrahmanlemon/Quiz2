import random
from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from employees.models import Department, Employee, Attendance, PerformanceReview, Salary


class Command(BaseCommand):
    help = "Seed the employees app with synthetic data using Faker."

    def add_arguments(self, parser):
        parser.add_argument("--departments", type=int, default=3, help="Number of departments to create (default: 3)")
        parser.add_argument("--employees", type=int, default=5, help="Number of employees to create (default: 5)")
        parser.add_argument("--days", type=int, default=15, help="Attendance days per employee (weekdays only) (default: 15)")
        parser.add_argument("--reviews", type=int, default=1, help="Performance reviews per employee (default: 1)")
        parser.add_argument("--salaries", type=int, default=2, help="Salary records per employee (default: 2)")
        parser.add_argument("--reset", action="store_true", help="Delete existing employees app data before seeding")
        parser.add_argument("--keep-departments", action="store_true", help="When used with --reset, keep Department records")

    @transaction.atomic
    def handle(self, *args, **options):
        try:
            from faker import Faker
        except Exception as e:  # pragma: no cover
            self.stderr.write(self.style.ERROR("Faker is required. Install with 'pip install Faker'."))
            raise e

        fake = Faker()
        Faker.seed(1234)
        random.seed(1234)

        dept_count = max(1, options["departments"])
        emp_count = max(4, options["employees"])  # ensure at least 4 employees
        days = max(1, options["days"])
        rev_count = max(1, options["reviews"])
        sal_count = max(1, options["salaries"])

        # Optional reset
        if options["reset"]:
            self.stdout.write(self.style.WARNING("Reset requested: deleting existing employees app data…"))
            # Delete child tables first to satisfy FK constraints
            Attendance.objects.all().delete()
            PerformanceReview.objects.all().delete()
            Salary.objects.all().delete()
            Employee.objects.all().delete()
            if not options["keep_departments"]:
                Department.objects.all().delete()

        # Departments
        self.stdout.write(self.style.MIGRATE_HEADING("Creating departments…"))
        departments: list[Department] = []
        for i in range(dept_count):
            name = f"{fake.unique.company()} Dept"
            dept, _ = Department.objects.get_or_create(name=name, defaults={"description": fake.catch_phrase()})
            departments.append(dept)

        # Employees
        self.stdout.write(self.style.MIGRATE_HEADING("Creating employees…"))
        titles = [
            "Software Engineer",
            "Senior Engineer",
            "HR Specialist",
            "Data Analyst",
            "Finance Manager",
            "Operations Coordinator",
        ]
        employees: list[Employee] = []
        for i in range(emp_count):
            dept = random.choice(departments)
            first = fake.first_name()
            last = fake.last_name()
            email = f"{first}.{last}.{i}@example.com".lower()
            emp = Employee.objects.create(
                department=dept,
                first_name=first,
                last_name=last,
                email=email,
                title=random.choice(titles),
                hire_date=fake.date_between(start_date="-5y", end_date="-1y"),
                is_active=True,
                date_of_birth=fake.date_between(start_date="-60y", end_date="-20y"),
                gender=random.choice(["Male", "Female", "Non-binary", "Prefer not to say"]),
            )
            employees.append(emp)

        # Salary history
        self.stdout.write(self.style.MIGRATE_HEADING("Creating salary records…"))
        for emp in employees:
            base = random.randint(45_000, 120_000)
            effective = emp.hire_date or timezone.now().date() - timedelta(days=365)
            for n in range(sal_count):
                Salary.objects.create(
                    employee=emp,
                    amount=base + n * random.randint(2_000, 8_000),
                    effective_date=effective + timedelta(days=180 * n),
                )

        # Attendance (weekdays only)
        self.stdout.write(self.style.MIGRATE_HEADING("Creating attendance records…"))
        today: date = timezone.now().date()
        for emp in employees:
            created = 0
            d = 1
            while created < days:
                day = today - timedelta(days=d)
                d += 1
                if day.weekday() >= 5:
                    continue
                status = random.choices([Attendance.PRESENT, Attendance.ABSENT], weights=[90, 10])[0]
                Attendance.objects.update_or_create(
                    employee=emp,
                    date=day,
                    defaults={"status": status},
                )
                created += 1

        # Performance Reviews
        self.stdout.write(self.style.MIGRATE_HEADING("Creating performance reviews…"))
        for emp in employees:
            for _ in range(rev_count):
                review_date = fake.date_between(start_date="-1y", end_date="today")
                score = random.randint(60, 100)
                PerformanceReview.objects.create(
                    employee=emp,
                    date=review_date,
                    score=score,
                    notes=fake.paragraph(nb_sentences=3),
                )

        self.stdout.write(self.style.SUCCESS("Seeding complete for employees app."))
