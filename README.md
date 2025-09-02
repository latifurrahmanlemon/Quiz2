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

This repository now includes a functional Django + DRF project scaffold implementing the requirements above.

Quick start (local):

1) Create and activate a virtualenv, then install deps:
   - `python -m venv .venv && source .venv/bin/activate`
   - `pip install -r requirements.txt`

2) Configure database (PostgreSQL recommended):
   - Copy `.env.example` to `.env` and adjust values, OR set `DATABASE_URL`.
   - For Docker, use `docker-compose up -d db` to start Postgres quickly.

3) Run migrations and create a superuser:
   - `python manage.py migrate`
   - `python manage.py createsuperuser`

4) (Optional) Seed sample data:
   - `python manage.py seed --employees 100 --departments 6 --create-superuser`

5) Start the API server:
   - `python manage.py runserver`

Key endpoints:
- Auth: `POST /api/token/`, `POST /api/token/refresh/` (JWT)
- Swagger UI: `GET /api/docs/` (schema at `/api/schema/`)
- Health: `GET /health/`
- CRUD: `/api/departments/`, `/api/employees/`, `/api/attendance/`, `/api/reviews/`, `/api/salaries/`
- CSV export: `GET /api/employees/export_csv/`
- Analytics: `GET /api/employees/analytics_summary/`, `headcount_by_department/`, `salary_distribution/`

Notes:
- Role-based access: read for everyone; write requires staff user.
- Pagination, filtering, throttling enabled via DRF settings; see `employee_data_analytics/settings.py`.
- Chart-ready JSON is returned by analytics endpoints for easy Chart.js integration.
