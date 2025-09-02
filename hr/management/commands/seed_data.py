import random
from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from hr.models import (
    Attendance,
    Department,
    Employee,
    EmployeeProject,
    PerformanceReview,
    Project,
)


class Command(BaseCommand):
    help = "Seed the database with synthetic HR data using Faker"

    def add_arguments(self, parser):
        parser.add_argument("--employees", type=int, default=5, help="Number of employees to create (default: 5)")
        parser.add_argument("--days", type=int, default=10, help="Attendance days per employee (default: 10)")
        parser.add_argument("--reviews", type=int, default=1, help="Performance reviews per employee (default: 1)")

    @transaction.atomic
    def handle(self, *args, **options):
        try:
            from faker import Faker
        except Exception as e:  # pragma: no cover
            self.stderr.write(
                self.style.ERROR(
                    "Faker is required. Install with 'pip install Faker' and retry."
                )
            )
            raise e

        fake = Faker()
        Faker.seed(42)
        random.seed(42)

        n_employees = max(4, options["employees"])  # ensure at least 4 employees
        days = max(1, options["days"])  # at least 1 day
        n_reviews = max(1, options["reviews"])  # at least 1 review each

        self.stdout.write(self.style.MIGRATE_HEADING("Creating departments…"))
        departments = []
        for code, name in [("ENG", "Engineering"), ("HR", "Human Resources"), ("FIN", "Finance")]:
            dept, _ = Department.objects.get_or_create(
                code=code,
                defaults={
                    "name": name,
                    "location": fake.city(),
                    "budget": random.randint(200_000, 2_000_000),
                },
            )
            departments.append(dept)

        self.stdout.write(self.style.MIGRATE_HEADING("Creating employees…"))
        employees: list[Employee] = []
        for i in range(n_employees):
            dept = random.choice(departments)
            first = fake.first_name()
            last = fake.last_name()
            email = f"{first}.{last}.{i}@example.com".lower()
            emp = Employee.objects.create(
                department=dept,
                manager=None,  # set later
                first_name=first,
                last_name=last,
                email=email,
                phone=fake.phone_number(),
                hire_date=fake.date_between(start_date="-5y", end_date="today"),
                salary=random.randint(50_000, 180_000),
                date_of_birth=fake.date_between(start_date="-60y", end_date="-20y"),
            )
            employees.append(emp)

        # Assign managers (a simple tree: first employee manages next two, etc.)
        for idx, emp in enumerate(employees):
            if idx == 0:
                continue
            emp.manager = employees[0 if idx < 3 else 1]
            emp.save(update_fields=["manager"])

        # Set department heads if not set
        for dept in departments:
            if dept.head_id is None:
                dept.head = random.choice(employees)
                dept.save(update_fields=["head"])

        self.stdout.write(self.style.MIGRATE_HEADING("Creating projects and assignments…"))
        projects = []
        for code, name in [("PRJ-ALPHA", "Alpha"), ("PRJ-BETA", "Beta")]:
            proj, _ = Project.objects.get_or_create(
                code=code,
                defaults={
                    "name": name,
                    "description": fake.sentence(nb_words=12),
                    "start_date": fake.date_between(start_date="-1y", end_date="-3mo"),
                    "end_date": None,
                    "status": random.choice(["ACTIVE", "PLANNED", "ON_HOLD"]),
                    "budget": random.randint(50_000, 500_000),
                },
            )
            projects.append(proj)

        roles = ["Engineer", "Senior Engineer", "HR Specialist", "Analyst", "Manager"]
        for emp in employees:
            for proj in random.sample(projects, k=random.randint(1, len(projects))):
                EmployeeProject.objects.get_or_create(
                    employee=emp,
                    project=proj,
                    defaults={
                        "role": random.choice(roles),
                        "allocation_percent": random.choice([50, 60, 80, 100]),
                        "assigned_date": fake.date_between(start_date="-10mo", end_date="-1mo"),
                        "release_date": None,
                    },
                )

        self.stdout.write(self.style.MIGRATE_HEADING("Creating attendance records…"))
        for emp in employees:
            d0: date = timezone.now().date()
            for d in range(days):
                day = d0 - timedelta(days=d + 1)
                if day.weekday() >= 5:
                    continue  # skip weekends
                status = random.choices(["PRESENT", "ABSENT", "LEAVE"], weights=[85, 10, 5])[0]
                if status == "PRESENT":
                    check_in_hour = random.choice(range(8, 11))
                    hours = random.choice([7.5, 8.0, 8.5, 9.0])
                    check_out_hour = min(int(check_in_hour + hours), 20)
                    Attendance.objects.update_or_create(
                        employee=emp,
                        date=day,
                        defaults={
                            "status": status,
                            "check_in": timezone.datetime.combine(day, timezone.datetime.min.time()).replace(hour=check_in_hour, minute=random.randint(0, 59)).time(),
                            "check_out": timezone.datetime.combine(day, timezone.datetime.min.time()).replace(hour=check_out_hour, minute=random.randint(0, 59)).time(),
                            "hours_worked": hours,
                            "notes": "",
                        },
                    )
                else:
                    Attendance.objects.update_or_create(
                        employee=emp,
                        date=day,
                        defaults={
                            "status": status,
                            "check_in": None,
                            "check_out": None,
                            "hours_worked": 0,
                            "notes": "",
                        },
                    )

        self.stdout.write(self.style.MIGRATE_HEADING("Creating performance reviews…"))
        for emp in employees:
            for _ in range(n_reviews):
                period_end = fake.date_between(start_date="-1y", end_date="today")
                period_start = period_end - timedelta(days=90)
                reviewer = random.choice([e for e in employees if e.id != emp.id])
                score = round(random.uniform(2.5, 4.8), 2)
                rating = (
                    "EXCEEDS" if score >= 4.2 else "MEETS" if score >= 3.0 else "BELOW"
                )
                PerformanceReview.objects.create(
                    employee=emp,
                    reviewer=reviewer,
                    period_start=period_start,
                    period_end=period_end,
                    review_date=period_end + timedelta(days=7),
                    score=score,
                    rating=rating,
                    comments=fake.paragraph(nb_sentences=3),
                    goals=fake.paragraph(nb_sentences=2),
                )

        self.stdout.write(self.style.SUCCESS("Seeding complete."))

