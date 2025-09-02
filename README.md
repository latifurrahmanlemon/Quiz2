# Quiz2
Django Project for testing by backend skill
# Employee Data Analytics — Django Project

This project implements an **Employee Data Generation & Analytics System** in **Django + DRF + PostgreSQL**.  
It covers **data modeling, API endpoints, authentication, throttling, Swagger docs, seeding with Faker, and visualization endpoints**.

---

## 🚀 Project Requirements

1. **Backend Framework**: Django + Django REST Framework (DRF).
2. **Database**: PostgreSQL.
3. **Models**:
   - Department
   - Employee
   - Attendance
   - PerformanceReview
   - Salary
4. **Features**:
   - JWT Authentication.
   - Role-based endpoints (CRUD for all models).
   - Pagination & Filtering.
   - Throttling (rate limiting).
   - Swagger API documentation.
   - CSV Export (employees).
   - Health-check endpoint.
   - Analytics endpoints (summary stats, department headcount, salary distribution, etc.).
   - Faker-based synthetic data generator.
   - Minimal chart-ready visualization (JSON for Chart.js).
5. **Nice-to-Have**:
   - Docker + docker-compose.
   - Basic pytest test cases.
   - Optional HTML visualization page with Chart.js.

---

## 📂 Project Structure

This repository includes a functional Django + DRF project scaffold that implements all the requirements above.

## ✅ Prerequisites
- Python 3.10+
- pip and virtualenv
- PostgreSQL 13+ (optional for production-like setup)
- Docker + Docker Compose (optional)

## ▶️ Local Setup (SQLite quick start)
SQLite is the default when no Postgres env is configured.

1) Create virtualenv and install dependencies
- `python -m venv .venv && source .venv/bin/activate`
- `pip install -r requirements.txt`

2) Run migrations and create an admin
- `python manage.py migrate`
- `python manage.py createsuperuser`

3) Start the development server
- `python manage.py runserver`

4) Open the app
- API docs: `http://127.0.0.1:8000/api/docs/`
- Admin: `http://127.0.0.1:8000/admin/`
 - Visualization: `http://127.0.0.1:8000/viz/`

## 🐘 Local Setup (PostgreSQL)
1) Provide database settings
- Copy `.env.example` to `.env` and set `DATABASE_URL`, e.g.
  - `DATABASE_URL=postgres://postgres:postgres@localhost:5432/employee_data_analytics`
  - Or set discrete `POSTGRES_*` env vars; see `.env.example` for options.

2) Run migrations and create an admin
- `python manage.py migrate`
- `python manage.py createsuperuser`

3) Start the server
- `python manage.py runserver`

Tip: Start a local Postgres with Docker
- `docker run --name eda-db -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=employee_data_analytics -p 5432:5432 -d postgres:15`

## 🐳 Docker Compose
This starts Postgres and the Django app.

1) Build and run
- `docker-compose up --build`

2) Access
- API docs: `http://localhost:8000/api/docs/`
- Admin: `http://localhost:8000/admin/`
 - Visualization: `http://localhost:8000/viz/`

3) Seed data (inside container)
- `docker-compose exec web python manage.py seed --employees 100 --departments 6`

## 🌱 Seeding Sample Data
- Install Faker is already in requirements, then run:
- `python manage.py seed --employees 100 --departments 6`
- Add `--create-superuser` to create `admin/admin` if missing.

## 🔐 JWT Authentication (Quick Test)
1) Create a user (or use your superuser)
2) Obtain token
- `curl -X POST http://127.0.0.1:8000/api/token/ -H 'Content-Type: application/json' -d '{"username":"<user>","password":"<pass>"}'`
3) Use the token
- Add header `Authorization: Bearer <access_token>` to API requests.

## 🔎 Key Endpoints
- Auth: `POST /api/token/`, `POST /api/token/refresh/` (JWT)
- Docs: `GET /api/docs/` (OpenAPI schema at `/api/schema/`)
- Health: `GET /health/`
- CRUD: `/api/v1/departments/`, `/api/v1/employees/`, `/api/v1/attendance/`, `/api/v1/reviews/`, `/api/v1/salaries/`
- Auth: `POST /api/v1/token/`, `POST /api/v1/token/refresh/`
- CSV: `GET /api/v1/employees/export_csv/`
- Analytics: `GET /api/v1/employees/analytics_summary/`, `/api/v1/employees/headcount_by_department/`, `/api/v1/employees/salary_distribution/`

## ℹ️ Notes
- Role-based access: read for everyone; writes require a staff user.
- Pagination, filtering, throttling configured in `employee_data_analytics/settings.py`.
- Analytics endpoints return Chart.js-ready JSON.

## 🧪 Running Tests
- Local: `pytest`
- With Docker (inside container): `docker-compose exec web pytest`
- Tests cover health check, CRUD basics, filtering, analytics endpoints, and CSV export.
