Employee Data Analytics (Django + DRF + Postgres)

Overview
- Django project: `employee_data_analytics` (using DRF, JWT, filters, Spectacular).
- Apps:
  - `employees`: API models (Department, Employee, Attendance, PerformanceReview, Salary) + Faker seeding.
  - `hr`: additional normalized HR models and simple HTML pages (home + lists) + Faker seeding.
- PostgreSQL via env (`DATABASE_URL` or `POSTGRES_*`), falls back to SQLite if unset.

Key URLs
- Home: `/`
- Admin: `/admin/`
- API root (v1): `/api/v1/`
- API docs (Swagger): `/api/docs/`
- OpenAPI schema: `/api/schema/`
- Health: `/health/` | Visualization: `/viz/`

Setup
1) Create venv and install deps
   - `python3 -m venv .venv`
   - `source .venv/bin/activate`  (Windows: `.venv\\Scripts\\activate`)
   - `pip install -r requirements.txt`

2) Configure environment
   - Copy `.env.example` to `.env` and edit, OR export variables.
   - To use SQLite locally, leave `DATABASE_URL` and `POSTGRES_DB` unset.
   - To use Postgres locally via Docker:
     - `docker compose up -d db`
     - `export DATABASE_URL=postgres://postgres:postgres@localhost:5432/employee_data_analytics`

3) Migrate
   - `python manage.py makemigrations && python manage.py migrate`

Create Superuser
- Using our helper command (sets/updates password):
  - `python manage.py create_superadmin --username admin --email admin@example.com --password Admin123!`
- Or standard Django non-interactive way:
  - `DJANGO_SUPERUSER_USERNAME=admin \
     DJANGO_SUPERUSER_EMAIL=admin@example.com \
     DJANGO_SUPERUSER_PASSWORD=Admin123! \
     python manage.py createsuperuser --noinput`

Seeding Data (Faker)
- Employees app only:
  - `python manage.py seed_employees --employees 5 --departments 3 --days 10 --reviews 1 --salaries 2`
  - Reset before seeding: add `--reset` (keep departments: `--keep-departments`).
- HR app only:
  - `python manage.py seed_data --employees 5 --days 10 --reviews 1`
- Seed both apps together:
  - `python manage.py seed_all --emp-reset --emp-keep-departments --emp-employees 5 --emp-days 10 --emp-reviews 1 --emp-salaries 2 --hr-employees 5 --hr-days 10 --hr-reviews 1`

Run
- `python manage.py runserver`
- Visit `http://127.0.0.1:8000/`

Notes
- If you see DB connection errors to a remote Postgres, unset `DATABASE_URL`/`POSTGRES_DB` to prefer SQLite for local dev, or ensure the Postgres server is reachable.
- The HTML pages are simple list views for quick browsing; the API is the primary interface for programmatic access.
