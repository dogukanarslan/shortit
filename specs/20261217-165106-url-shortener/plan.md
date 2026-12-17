# Implementation Plan: URL Shortener

**Branch**: `20261217-165106-url-shortener` | **Date**: 2026-12-17 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/20261217-165106-url-shortener/spec.md`

## Summary

Build a minimal URL shortening service: accept a long URL, return a short link, and redirect short-code requests to the original URL. Implementation uses Django + Django REST Framework with PostgreSQL for persistence, run via Docker Compose. The service is unauthenticated and exposes a small DRF API for creation plus a plain redirect endpoint for resolution. No caching, analytics, or async processing is introduced (none required by the spec).

## Technical Context

**Language/Version**: Python 3.12  
**Primary Dependencies**: Django 5.x, Django REST Framework, psycopg (PostgreSQL driver), gunicorn (container entry)  
**Storage**: PostgreSQL (single primary datastore; source of truth for short-link mappings)  
**Testing**: None (per constitution: no automated test suites/scaffolding). Verification is manual/operational (curl/browser + Django admin shell checks).  
**Target Platform**: Linux server containers (Docker Compose)  
**Project Type**: Web service (single Django project, backend only)  
**Performance Goals**: Correctness-focused for initial slice; handle normal small-service traffic (no specific throughput target in spec)  
**Constraints**: No auth, no caching, no analytics; reject invalid URLs; 404 for unknown codes; preserve original URL exactly; keep design simple (YAGNI)  
**Scale/Scope**: Single service, one domain entity (`ShortLink`), two endpoints (create + redirect)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Simplicity First**: PASS. Single Django app, one model, one serializer, one API view, one redirect view. No custom frameworks or extra layers.
- **II. Fixed, Boring Stack**: PASS with noted scope boundary.
  - Django + DRF: used. 
  - PostgreSQL: only persistent datastore.
  - Docker Compose: defines how services run together.
  - Redis / RabbitMQ / Celery: mandated by constitution as platform stack components. This feature requires no caching and no background work (spec explicitly out of scope). To honor simplicity/YAGNI, they are **not added** to this feature's runtime or compose wiring now; the settings/layout will not preclude adding them later. *Key decision rationale*: adding unused services/worker processes would add operational complexity without serving a current requirement; the spec also excludes caching. This is recorded as a conscious, minimal deviation-by-deferral limited to unused components.
- **III. API & Domain Clarity**: PASS. DRF serializer validates input at boundary; views are explicit; errors are clear/consistent.
- **IV. Async & Data Boundaries**: PASS. No long-running work in requests; no async needed. PostgreSQL is the source of truth; no Redis used.
- **V. No Automated Tests, But Explain Key Decisions**: PASS. No tests added. Key decisions documented in this plan and will be noted in code where non-obvious (code generation, redirect status).

**Gate result**: PASS (with documented Redis/Celery/RabbitMQ deferral justified by spec scope + simplicity).

## Key Design Decisions

1. **Short code generation**: Generate a cryptographically random, URL-safe base62 code (length 7, alphabet `[A-Za-z0-9]`) using Python `secrets`. On the extremely unlikely collision, retry a small fixed number of times before failing. *Why*: simple, no external dependency, no predictable/sequential IDs; 62^7 gives ample space for this scope.
2. **Redirect status code**: Use HTTP 302 (Found/temporary) for redirects. *Why*: keeps the mapping changeable in future (no permanent browser caching of the redirect) and is the simplest safe default; spec only requires "redirects".
3. **No deduplication of identical URLs**: Each accepted submission creates a new short code. *Why*: matches spec assumption; avoids extra lookup/uniqueness complexity.
4. **Validation rules**: Accept only absolute `http`/`https` URLs. Enforced via DRF `URLField` plus an explicit scheme check (`http`/`https`) to reject other schemes (e.g., `ftp`, `javascript`). Blank/whitespace rejected by serializer. *Why*: matches FR-002/edge cases precisely; explicit scheme check avoids relying on defaults that may allow unwanted schemes.
5. **Unknown/malformed codes**: Lookup by exact code; missing record returns 404. *Why*: satisfies FR-007/FR-009 with default Django/DRF behavior.
6. **Original URL preserved exactly**: Store and return the submitted URL string as-is (no normalization). *Why*: FR-008.
7. **Project layout**: Single Django project (`config`) with one app (`shortener`). *Why*: smallest structure that fits; no extra services/apps.
8. **Runtime/config**: Environment variables for `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, and `DATABASE_*`/`DATABASE_URL`-style settings; no hardcoded secrets. Docker Compose wires `web` + `db`.

## Project Structure

### Documentation (this feature)

```text
specs/20261217-165106-url-shortener/
├── plan.md              # This file
└── spec.md              # Feature specification
```

### Source Code (repository root)

```text
docker-compose.yml           # Service wiring (web, db)
Dockerfile                   # Python/Django app image
requirements.txt             # Pinned/minimal Python dependencies
.env.example                 # Documented environment variables (no secrets)
manage.py
config/
├── __init__.py
├── settings.py              # Env-driven settings; Postgres config
├── urls.py                  # Root URL routing (API + redirect)
├── asgi.py
└── wsgi.py

shortener/
├── __init__.py
├── apps.py
├── models.py                # ShortLink model
├── serializers.py           # Input validation + response shape
├── views.py                 # Create (DRF APIView/ViewSet) + redirect view
├── urls.py                  # App URL wiring (if separated; kept minimal)
├── utils.py                 # Short-code generation (small, explicit)
├── migrations/
│   └── __init__.py
└── admin.py                 # Optional minimal admin registration (convenience)
```

**Structure Decision**: Single Django project at repository root. This is the default/simple option for one small backend service and matches the fixed stack. No separate frontend or extra projects.

## Data Model

### `ShortLink`

| Field | Type | Constraints | Notes |
|-------|------|-------------|-------|
| `id` | bigint/auto PK | primary key | default Django PK |
| `code` | string (e.g. `CharField(max_length=16)`) | unique, indexed, non-empty | opaque short identifier; generated server-side |
| `original_url` | text/URL (`TextField` or `URLField(max_length=2048)`) | non-null | exact submitted URL; validated as absolute http/https at API boundary |
| `created_at` | datetime | auto-set on create | for basic record-keeping |

Notes:
- Uniqueness enforced at DB level on `code` (guards against race collisions).
- No user/ownership fields (no auth).
- PostgreSQL is the durable source of truth.

## API Contract

Base: `http://<host>/`

### 1) Create short link

- **Endpoint**: `POST /api/links/`
- **Request body** (JSON):
  ```json
  { "url": "https://example.com/some/long/path" }
  ```
- **Success response**: `201 Created`
  ```json
  {
    "code": "Ab3xY9k",
    "short_url": "http://<host>/Ab3xY9k/",
    "original_url": "https://example.com/some/long/path"
  }
  ```
- **Validation error**: `400 Bad Request` (DRF-style error body), e.g.
  ```json
  { "url": ["Enter a valid absolute http or https URL."] }
  ```
- **Behavior**: validates URL (absolute http/https only). On success generates unique code, persists mapping, returns short link. On invalid input, creates nothing.

### 2) Redirect by code

- **Endpoint**: `GET /<code>/`
- **Success response**: `302 Found` with `Location: <original_url>`
- **Not found**: `404 Not Found` when code does not exist (including malformed/unknown codes).

### Error/behavior notes
- No authentication required.
- Responses are JSON for the API endpoint; redirect endpoint returns an HTTP redirect (or 404).
- No caching headers/analytics behavior added.

## Runtime & Docker Compose Design

### Services (docker-compose.yml)

- **db**: `postgres` pinned to a current stable major (e.g. `postgres:17-alpine`) with env (`POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`) and a named volume for data. *Why pinned major*: reproducible builds; avoid `latest` drift. (16 was not intentional; pick the newest major supported by your environment.)
- **web**: Django app built from `Dockerfile`; depends on `db`; exposes port (e.g. `8000:8000`); runs migrations then starts server (`gunicorn config.wsgi:application --bind 0.0.0.0:8000`). *Why gunicorn*: simple, realistic container entry (runserver is dev-only).

*Key decision*: Only `db` and `web` are defined because only they are required for this feature. Redis/RabbitMQ/Celery are not wired since no caching/async work exists; adding them now would violate simplicity without benefit. This is the deferral noted in Constitution Check.

### Environment variables

Documented in `.env.example` (no real secrets):
- `SECRET_KEY` (insecure local-dev fallback allowed when `DEBUG=true`; override via env)
- `DEBUG` (default true for local development; override via env)
- `ALLOWED_HOSTS`
- `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST=db`, `POSTGRES_PORT=5432`

*Note*: Production deployment/hardening is intentionally out of scope for now; settings favor local development.

## Implementation Phases (high-level)

1. **Project bootstrap**: create Django project (`config`) and app (`shortener`), add requirements, Dockerfile, docker-compose, `.env.example`.
2. **Model & migration**: implement `ShortLink` model with unique `code` index; create migration.
3. **Code generation utility**: small `generate_code()` with collision retry.
4. **API create endpoint**: DRF serializer (validate http/https URL) + view that creates mapping and returns `code`/`short_url`/`original_url` (201).
5. **Redirect endpoint**: resolve code, 302 redirect to original URL or 404.
6. **URL routing**: wire `POST /api/links/` and `GET /<code>/`.
7. **Manual verification** (no automated tests): run via Docker Compose and confirm acceptance scenarios.

## Manual Verification (how to run/verify)

Run:
```bash
docker compose up --build
# in another shell (first run): docker compose exec web python manage.py migrate
```

Verify (examples):
```bash
# create (expect 201 + short_url/code/original_url)
curl -i -X POST http://localhost:8000/api/links/ \
  -H 'Content-Type: application/json' \
  -d '{"url":"https://example.com/some/long/path"}'

# redirect (expect 302 Location to original)
curl -i http://localhost:8000/<code>/

# invalid URL (expect 400, no record created)
curl -i -X POST http://localhost:8000/api/links/ \
  -H 'Content-Type: application/json' \
  -d '{"url":"not-a-url"}'

# unknown code (expect 404)
curl -i http://localhost:8000/doesnotexist
```

Confirm original URL is preserved exactly and invalid submissions create no stored short link (e.g., check via `docker compose exec web python manage.py shell`).

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Redis/RabbitMQ/Celery not wired in this feature's compose/runtime | Spec explicitly excludes caching/analytics and defines no async work; adding unused services increases operational complexity | Wiring idle services/worker "for completeness" would violate Simplicity First/YAGNI and provide no current value; platform stack can be added when a feature requires it |
