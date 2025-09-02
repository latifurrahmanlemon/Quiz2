from django.core.management import BaseCommand, call_command


class Command(BaseCommand):
    help = "Seed all demo data: employees app and hr app."

    def add_arguments(self, parser):
        # employees app options
        parser.add_argument("--emp-departments", type=int, default=3, help="Employees app: departments count")
        parser.add_argument("--emp-employees", type=int, default=5, help="Employees app: employees count")
        parser.add_argument("--emp-days", type=int, default=10, help="Employees app: attendance days per employee")
        parser.add_argument("--emp-reviews", type=int, default=1, help="Employees app: reviews per employee")
        parser.add_argument("--emp-salaries", type=int, default=2, help="Employees app: salary records per employee")
        parser.add_argument("--emp-reset", action="store_true", help="Employees app: reset data before seeding")
        parser.add_argument(
            "--emp-keep-departments",
            action="store_true",
            help="Employees app: keep departments when used with --emp-reset",
        )

        # hr app options
        parser.add_argument("--hr-employees", type=int, default=5, help="HR app: employees count")
        parser.add_argument("--hr-days", type=int, default=10, help="HR app: attendance days per employee")
        parser.add_argument("--hr-reviews", type=int, default=1, help="HR app: reviews per employee")

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING("Seeding employees app…"))
        call_command(
            "seed_employees",
            departments=options["emp_departments"],
            employees=options["emp_employees"],
            days=options["emp_days"],
            reviews=options["emp_reviews"],
            salaries=options["emp_salaries"],
            reset=options["emp_reset"],
            keep_departments=options["emp_keep_departments"],
        )

        self.stdout.write(self.style.MIGRATE_HEADING("Seeding hr app…"))
        call_command(
            "seed_data",
            employees=options["hr_employees"],
            days=options["hr_days"],
            reviews=options["hr_reviews"],
        )

        self.stdout.write(self.style.SUCCESS("Seed all complete."))

