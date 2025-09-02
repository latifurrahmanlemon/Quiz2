Employee Portal (Django + Postgres)

Overview
- Normalized Django models for core HR data: employees, departments, attendance, performance reviews, and projects (M2M with roles).
- PostgreSQL-ready settings via environment variables.
- Faker-based management command to seed synthetic data for 4–5 employees and related records.

Project Structure
- manage.py
- config/ (Django project settings, urls, wsgi, asgi)
- hr/ (app with models, admin, and a seeding command)

Quick Start
1) Create and activate a virtualenv
   - python -m venv .venv
   - source .venv/bin/activate  (Windows: .venv\\Scripts\\activate)

2) Install dependencies
   - pip install -r requirements.txt

3) Configure environment
   - Copy .env.example to .env and adjust values, or export environment variables directly.
   - Required vars for Postgres:
       - DJANGO_SECRET_KEY
       - DJANGO_DEBUG ("1" or "0")
       - DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT

4) Create database and run migrations
   - createdb employee_portal  (or use your preferred tool)
   - python manage.py makemigrations
   - python manage.py migrate

5) Seed synthetic data
   - python manage.py seed_data --employees 5 --days 10 --reviews 1

6) Run the server
   - python manage.py runserver

Models Summary
- Department: name, code, location, budget, head (FK), created_at, updated_at
- Employee: department (FK), manager (self-FK), first/last name, email, phone, hire_date, salary, date_of_birth
- Project: name, code, description, start/end dates, status, budget; employees M2M through EmployeeProject
- EmployeeProject (through): employee, project, role, allocation_percent, assigned_date, release_date
- Attendance: employee, date, status, check_in, check_out, hours_worked, notes
- PerformanceReview: employee, reviewer, period, review_date, score, rating, comments, goals

Notes
- Relationships used: ForeignKey (Employee->Department, Employee->Employee manager), ManyToMany via through (Employee<->Project), and FK links for Attendance and PerformanceReview.
- The seeding command uses Faker to create realistic test data; adjust counts with CLI flags.
