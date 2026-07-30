# Dicoding Jobs — Backend API

Django + Django REST Framework backend for Dicoding job (job vacancy CRUD,
browsing, search). Built to pair with a Next.js frontend, using MySQL as the
database.

## Tech Stack

- Django 6.0 + Django REST Framework
- MySQL (via `pyMySql`)
- `django-filter` for query-param filtering
- `django-cors-headers` for the Next.js frontend origin
- `python-decouple` for environment-based configuration

## Project Structure

```
config/                  # Project settings, root URLs, WSGI/ASGI
core/                     # Shared, reusable building blocks
  pagination.py           #   consistent pagination envelope
  exceptions.py            #   consistent error envelope (custom exception handler)
  responses.py              #   consistent success envelope helper
apps/
  companies/               # Company model + CRUD (referenced by jobs)
  jobs/                     # Job vacancy model, serializers, filters, views
    management/commands/
      seed_data.py           # populates sample data matching the Figma mockups
```

Each Django app is self-contained (models/serializers/views/urls/admin), and
cross-cutting concerns (pagination, error formatting, response shape) live in
`core/` so they're reused rather than duplicated across apps.

## Setup

### 1. Prerequisites
- Python 3.11+
- A running MySQL server (8.0+ recommended)

### 2. Install dependencies

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure environment

```bash
cp .env.example .env
```

Edit `.env` and fill in your MySQL credentials:

```
DB_NAME=jobportal_db
DB_USER=root
DB_PASSWORD=yourpassword
DB_HOST=127.0.0.1
DB_PORT=3306
```

Create the database first :

```sql
CREATE DATABASE jobportal_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

> **No MySQL handy right now?** Set `USE_SQLITE=True` in `.env` to run against
> a local SQLite file instead — useful for a quick spin-up without a MySQL
> server, though MySQL is what's configured for actual use/deployment.

### 4. Migrate + (optionally) seed sample data

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py seed_data          # creates Dicoding Indonesia + 4 sample jobs
python manage.py createsuperuser    # optional, for /admin/
```

### 5. Run the server

```bash
python manage.py runserver
```

API is now available at `http://127.0.0.1:8000/api/`.

## API Reference

All responses share a consistent envelope.

**Paginated list responses:**
```json
{
  "success": true,
  "message": "Data retrieved successfully",
  "pagination": {
    "count": 4,
    "total_pages": 1,
    "current_page": 1,
    "page_size": 10,
    "next": null,
    "previous": null
  },
  "data": [ /* ... */ ]
}
```

**Single-object responses (retrieve/create/update/delete):**
```json
{ "success": true, "message": "Job vacancy created successfully", "data": { /* ... */ } }
```

**Error responses** (validation errors, 404s, unexpected errors):
```json
{
  "success": false,
  "message": "Request could not be processed",
  "errors": ["salary_max: Maximum salary cannot be less than minimum salary."]
}
```

### Jobs — `/api/jobs/`

| Method | URL                | Description                    |
|--------|--------------------|---------------------------------|
| GET    | `/api/jobs/`         | List jobs (paginated, filterable, searchable) |
| POST   | `/api/jobs/`         | Create a job vacancy            |
| GET    | `/api/jobs/{id}/`    | Retrieve one job (full detail)  |
| PUT    | `/api/jobs/{id}/`    | Full update                     |
| PATCH  | `/api/jobs/{id}/`    | Partial update                  |
| DELETE | `/api/jobs/{id}/`    | Delete a job                    |

**Query parameters on `GET /api/jobs/`:**

| Param                | Example                          | Notes                                  |
|-----------------------|-----------------------------------|-----------------------------------------|
| `search`               | `?search=Developer`                | Matches against `title` and `position` |
| `employment_type`      | `?employment_type=full_time`       | `full_time` \| `part_time` \| `contract` \| `intern` |
| `position`              | `?position=Android`                | Partial match                          |
| `location`              | `?location=Bandung`                | Partial match                          |
| `is_remote`             | `?is_remote=true`                  |                                         |
| `minimum_experience`    | `?minimum_experience=1-3`           | `<1` \| `1-3` \| `4-5` \| `6-10` \| `10+` |
| `company`               | `?company=1`                        | Filter by company id                   |
| `active`                | `?active=true`                      | Only vacancies still open              |
| `ordering`              | `?ordering=-created_at`             | `created_at` \| `active_until` \| `title` \| `salary_min` (prefix `-` for descending) |
| `page`, `page_size`     | `?page=2&page_size=20`              | `page_size` capped at 50               |

**Example — create a job:**
```bash
curl -X POST http://127.0.0.1:8000/api/jobs/ \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Android Developer",
    "position": "Android Developer",
    "company_id": 1,
    "employment_type": "full_time",
    "required_candidates": 2,
    "active_until": "2026-12-30",
    "location": "Bandung",
    "is_remote": false,
    "description": "<h2>Deskripsi Pekerjaan</h2><p>...</p>",
    "salary_min": 8000000,
    "salary_max": 15000000,
    "show_salary": true,
    "minimum_experience": "4-5"
  }'
```

### Companies — `/api/companies/`

Standard CRUD (`GET`/`POST` on `/api/companies/`, `GET`/`PUT`/`PATCH`/`DELETE`
on `/api/companies/{id}/`), plus `?search=` on `name`, `sector`, `location`.
Exposed mainly so the "create vacancy" form can list/create companies for the
selector.

## Validation Rules

- `title` cannot be blank
- `required_candidates` must be ≥ 1
- `active_until` cannot be in the past
- `salary_min` cannot be negative
- `salary_max`, if provided, cannot be less than `salary_min`

## Testing

Tests use `pytest` + `pytest-django` and run against an in-memory SQLite
database (see `config/settings_test.py`) — they never touch your real MySQL
database, so `USE_SQLITE`/MySQL setup in `.env` doesn't matter for testing.

```bash
pip install -r requirements-dev.txt
python -m pytest                                    # run everything
python -m pytest apps/jobs                          # just the jobs app
python -m pytest -k "test_create"                   # by name
python -m pytest --cov=apps --cov-report=term-missing  # with coverage
```

Test layout:

```
conftest.py                        # shared fixtures (api_client)
apps/companies/tests/
  factories.py                     # CompanyFactory (factory_boy)
  test_api.py                      # integration: HTTP requests against /api/companies/
apps/jobs/tests/
  factories.py                     # JobFactory
  test_models.py                   # unit: Job model behavior (is_active, __str__, ordering)
  test_serializers.py              # unit: JobWriteSerializer validation rules
  test_api.py                      # integration: full CRUD, search, filters, pagination, 404s
```

**Unit vs. integration, concretely:**
- `test_models.py` / `test_serializers.py` are unit tests — they instantiate
  a model or serializer directly and check its behavior in isolation, no
  HTTP involved.
- `test_api.py` files are integration tests — they use DRF's `APIClient` to
  make real HTTP requests through the full stack (URL routing → view →
  serializer → filter → pagination → database) and assert on the actual
  JSON response, the same way the Next.js frontend or a `curl` call would
  see it.

## Notes / Design Decisions

- **List vs. detail serializers** are split so the listing/search endpoint
  stays lightweight (no `description` HTML payload on every card), while the
  detail endpoint returns everything needed for the job detail page.
- **`core/`** holds pagination, exception handling, and the success-response
  helper so both `apps/jobs` and `apps/companies` (and any future app) share
  one consistent response shape instead of each view inventing its own.