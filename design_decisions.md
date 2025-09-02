# Design Decisions

This document captures the key architectural choices, technologies used, and the reasoning behind them for the Employee Data Analytics project.

## Goals
- Provide a normalized data model for core HR entities (employees, departments, attendance, salaries, performance reviews, projects).
- Expose a clean REST API for analytics and CRUD operations.
- Ship with reproducible synthetic data via Faker to support demos and testing.
- Offer a minimal HTML UI to quickly browse data without building a full frontend.
- Be easy to run locally (SQLite) and in production (PostgreSQL), with clear environment configuration.

## Architecture Overview
- Django project: `employee_data_analytics` (settings, URLs, integrations)
- Apps:
  - `employees`: Primary API models and endpoints; analytics helpers, filters; Faker seeding.
  - `hr`: Additional normalized models and simple HTML list pages (home + lists); Faker seeding.
- Documentation: OpenAPI 3 schema with Swagger UI and Redoc.
- Authentication: JWT (djangorestframework-simplejwt) for API; Django admin for staff access.

## Technologies & Rationale
- Django: Mature, batteries-included web framework with ORM, admin, and strong ecosystem.
- Django REST Framework (DRF): De facto standard for building REST APIs in Django.
- DRF Spectacular: OpenAPI 3 generator that integrates well with DRF and supports Swagger/Redoc; actively maintained.
- SimpleJWT: Lightweight JSON Web Token auth for stateless API access.
- PostgreSQL: Robust RDBMS for production with strong feature set; SQLite fallback simplifies local development.
- Faker: Generates realistic-looking synthetic data for demos/testing.

## Data Modeling
- Normalization: Separate tables for key concepts with explicit relationships.
  - Employees belong to Departments; self-FK for managers (in `hr` app); salaries are separate to track history.
  - Attendance references employee and date (unique together per-day records).
  - Performance reviews reference employee and reviewer with period boundaries (in `hr` app) or a single review date (in `employees` app), covering both simple and richer cases.
  - Projects (in `hr`) use a ManyToMany through table `EmployeeProject` to capture role, allocation, and assignment dates.
- Indexes: Added composite index on employee names and single index on email for fast lookup; unique constraints on emails and per-day attendance.
- Trade-off: Kept 2 apps to demonstrate both an API-centric model set (`employees`) and a richer HR schema (`hr`). This allows showcasing multiple relationships and seeders without coupling concerns.

## API Layer
- ViewSets for CRUD on Departments, Employees, Attendance, Reviews, Salaries.
- Custom analytics endpoints on Employees (CSV export, summary stats, headcount by department, salary distribution).
- Filtering, search, and ordering configured where appropriate.
- Permissions: `IsAdminOrReadOnly` pattern to allow reads to all and restrict writes to staff/admin.

## Authentication & Authorization
- JWT via SimpleJWT for programmatic access (mobile/SPA/automation).
- Django admin for operational tasks and data inspection.
- Rationale: JWT is easy to integrate and understand; admin gives “out-of-the-box” data management UI.

## API Documentation
- DRF Spectacular generates OpenAPI 3 schema at `/api/schema/`.
- Swagger UI at `/api/docs/` and Redoc at `/api/redoc/` provide interactive documentation.
- Summaries and descriptions added to improve readability; custom endpoints include response schemas.
- Rationale: Spectacular’s correctness and maintenance track record made it preferable to drf-yasg.

## HTML UI
- Minimal Bootstrap-based templates for a home page and list views (employees, departments, projects, attendance, reviews).
- Navigation links to admin, API root, Swagger, Redoc, schema, health, and visualization.
- Rationale: Quick inspection of data without requiring a separate SPA; keeps focus on API.

## Seeding Strategy
- Management commands:
  - `seed_employees`: Seeds departments, employees, salaries, attendance, and performance reviews (employees app).
  - `seed_data`: Seeds departments, employees, projects, attendance, and performance reviews (hr app).
  - `seed_all`: Orchestrates both seeders with configurable sizes.
  - `create_superadmin`: Creates/updates a superuser account with provided credentials.
- Reset option in `seed_employees` to clear existing data (with optional keep-departments) for reproducibility.
- Deterministic-ish: Seeded with fixed RNG seeds for consistency while retaining variability.

## Settings & Environment
- Defaults to SQLite when `DATABASE_URL`/`POSTGRES_DB` are not set for frictionless local dev.
- Reads configuration from environment variables or `.env` (via shell export in tooling).
- Docker Compose provided for local Postgres if desired.
- Rationale: Environment-driven config is a standard 12-factor approach; supports multiple deployment targets.

## Error Handling & Validation
- DRF handles serializer validation and consistent error responses.
- Unique constraints and indexes at the DB layer guard against duplicates.
- Simple view exceptions bubble to DRF/Django with sensible defaults; can be extended with custom exception handlers if needed.

## Performance Considerations
- Select-related used in list endpoints to reduce N+1 queries where appropriate.
- DB indexes on frequent lookups (email, names) and uniqueness constraints.
- Pagination via DRF default to keep responses bounded.

## Security Considerations
- JWT for API access; HTTPS assumed in production.
- Admin restricted to staff; superuser creation is explicit via management command.
- SECRET_KEY and DB credentials kept in environment variables.

## Testing Approach (lightweight)
- Seeders enable rapid manual/automated testing scenarios.
- Structure is compatible with Django/DRF test suites (not included here to keep scope focused, but easy to add).

## Deployment Notes
- Local: run on SQLite or Postgres via Docker; `.env.example` provided.
- Production: set `DATABASE_URL`, strong `DJANGO_SECRET_KEY`, host allowlist, and disable debug.
- Static files: `STATIC_ROOT` configured; serve via a proper web server/CDN in production.

## Alternatives Considered
- drf-yasg vs DRF Spectacular: Chose Spectacular for OpenAPI 3-first support and simpler integration.
- Single app vs two apps: Two apps (`employees`, `hr`) demonstrate different modeling approaches and keep the demo flexible without over-coupling.
- Only Postgres vs SQLite fallback: SQLite makes quick starts trivial; Postgres remains the target for persistence and concurrency.
- Raw SQL vs ORM: Stuck to ORM for portability and maintainability; analytics endpoints still allow efficient queries with annotations.

## Future Enhancements
- Add detailed object views and create/edit forms in HTML UI (or a SPA).
- Add richer OpenAPI examples and error schemas.
- Add background jobs for large seed operations or scheduled analytics.
- Add role-based permissions beyond admin/read-only.
- Introduce CI with tests and linting; add fixtures for deterministic datasets.

## Architecture Diagram

```mermaid
flowchart LR
    A[Browser / Client] -->|HTML| B[Django URLs]
    A -->|REST| C[DRF ViewSets]
    C --> D[Serializers]
    D --> E[(Database\nPostgreSQL / SQLite)]
    subgraph Apps
      F[employees models]
      G[hr models]
    end
    E <-- ORM --> F
    E <-- ORM --> G
    A --> H[Admin]
    H --> E
    C --> I[DRF Spectacular]
    I --> J[/api/schema/]
    I --> K[/api/docs/ Swagger]
    I --> L[/api/redoc/ Redoc]
    M[JWT Auth\n(SimpleJWT)] --> C
    N[Faker Seeders\n(seed_employees, seed_data, seed_all)] --> E
```

## How To Review

1) Setup and run
   - Create venv and install: `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
   - Migrate DB: `python manage.py migrate`
   - Start server: `python manage.py runserver`

2) Quick smoke test (UI)
   - Home: `http://127.0.0.1:8000/` — links to Admin, API, Swagger, Redoc, Schema.
   - Admin: `http://127.0.0.1:8000/admin/` — login with the superadmin you created.

3) API docs & schema
   - Swagger: `http://127.0.0.1:8000/api/docs/`
   - Redoc: `http://127.0.0.1:8000/api/redoc/`
   - OpenAPI JSON: `http://127.0.0.1:8000/api/schema/`

4) Authentication (optional)
   - Obtain token: `POST /api/v1/token/` with username/password.
   - Use “Authorize” in Swagger with `Bearer <access_token>`.

5) Seed data
   - Employees app only: `python manage.py seed_employees --reset --keep-departments --employees 5 --days 10`
   - HR app only: `python manage.py seed_data --employees 5 --days 10`
   - Both apps: `python manage.py seed_all --emp-reset --emp-keep-departments`

6) Verify data counts
   - `python manage.py shell -c "from employees.models import Employee; from hr.models import Employee as HRE; print(Employee.objects.count(), HRE.objects.count())"`

7) Explore API
   - List endpoints under `/api/v1/` for Departments, Employees, Attendance, Reviews, Salaries.
   - Try filters/search/order; test analytics endpoints under Employees (CSV export, summary, headcount, salary distribution).

8) Optional DB target
   - For Postgres, set `DATABASE_URL` or `POSTGRES_*` in `.env`; for quick local dev, leave them unset to use SQLite.
