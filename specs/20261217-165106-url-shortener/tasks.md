# Implementation Tasks: URL Shortener

**Feature Directory**: `specs/20261217-165106-url-shortener`  
**Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md)  
**Created**: 2026-12-17

> All tasks use checklist format. Order reflects dependency order; complete earlier phases first.
> Per constitution Principle V, **no automated tests** are added — verification is manual/operational.
> Per constitution Principle I/II, Redis/RabbitMQ/Celery are intentionally deferred (see plan.md Complexity Tracking).

## Phase 1: Setup

- [ ] [T001] Add pinned `psycopg[binary]` and `gunicorn` dependencies to `requirements.txt`
- [ ] [T002] Create `Dockerfile` (Python 3.12 base, install `requirements.txt`, `gunicorn config.wsgi:application --bind 0.0.0.0:8000` entry)
- [ ] [T003] Create `docker-compose.yml` with `db` (`postgres:17-alpine` + named volume) and `web` (build from `Dockerfile`, `depends_on: db`, port `8000:8000`, migrate then serve)
- [ ] [T004] Create `.env.example` documenting `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST=db`, `POSTGRES_PORT=5432` (no real secrets)
- [ ] [T005] Create the `shortener` app package skeleton: `shortener/__init__.py`, `shortener/apps.py`, `shortener/migrations/__init__.py`

## Phase 2: Foundational (blocking — must complete before user stories)

- [ ] [T006] Refactor `config/settings.py` to load `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS` from environment, configure PostgreSQL `DATABASES` from `POSTGRES_*` vars, and add `shortener` to `INSTALLED_APPS` (no hardcoded secrets)
- [ ] [T007] Define the `ShortLink` model in `shortener/models.py` with unique/indexed `code` (`CharField(max_length=16)`), `original_url` (`URLField(max_length=2048)`), and `created_at` (`auto_now_add=True`)
- [ ] [T008] Generate the initial migration `shortener/migrations/0001_initial.py` for the `ShortLink` model
- [ ] [T009] Implement `generate_code()` in `shortener/utils.py`: URL-safe base62 (`[A-Za-z0-9]`, length 7) via `secrets`, with a small fixed collision-retry loop
- [ ] [T010] Include the app URLconf in `config/urls.py` (`path("", include("shortener.urls"))`) as the routing hook for both endpoints
- [ ] [T011] Register `ShortLink` in `shortener/admin.py` for manual record inspection during verification (no automated tests)

## Phase 3: User Story 1 — Create a short link (Priority: P1)

- [ ] [T012] Implement `ShortLinkSerializer` in `shortener/serializers.py`: validate `url` as an absolute URL via DRF `URLField` and expose response fields `code`, `short_url`, `original_url`
- [ ] [T013] Implement the create endpoint view in `shortener/views.py`: POST handler that validates via `ShortLinkSerializer`, calls `generate_code()` from `shortener/utils.py`, persists `ShortLink`, and returns `201` with `code`/`short_url`/`original_url` (build `short_url` from the request host; no auth)
- [ ] [T014] Wire `POST /api/links/` in `shortener/urls.py` (create `shortener/urls.py` with `urlpatterns`) and confirm it resolves through `config/urls.py`
- [ ] [T015] Manually verify US1 acceptance scenarios (valid URL → unique, path-safe code; two different URLs → distinct codes) using the curl commands in `specs/20261217-165106-url-shortener/plan.md`

## Phase 4: User Story 2 — Redirect to the original URL (Priority: P1)

- [ ] [T016] Implement the redirect view in `shortener/views.py`: look up `ShortLink` by exact `code` and return `302` with `Location` set to the stored `original_url` unchanged
- [ ] [T017] Wire `GET /<code>/` in `shortener/urls.py` (ensure the create route `/api/links/` is not shadowed by the code route)
- [ ] [T018] Manually verify US2 acceptance scenarios (existing code → `302` to the exact submitted URL) using the curl commands in `specs/20261217-165106-url-shortener/plan.md`

## Phase 5: User Story 3 — Handle invalid or unknown links (Priority: P2)

- [ ] [T019] Add an explicit scheme check in `shortener/serializers.py` so only absolute `http`/`https` URLs pass (reject blank/whitespace and unsupported schemes such as `ftp`/`javascript` with a clear `400` and no persisted record)
- [ ] [T020] Confirm unknown/malformed codes return `404` in `shortener/views.py` via exact-code lookup (`get_object_or_404`) with no redirect to an unintended destination (FR-007/FR-009)
- [ ] [T021] Manually verify US3 acceptance scenarios in `specs/20261217-165106-url-shortener/spec.md` (invalid rejected with no stored link, unknown code → `404`, valid submission after a rejection succeeds) using the curl commands in `specs/20261217-165106-url-shortener/plan.md`

## Phase 6: Polish

- [ ] [T022] Add brief rationale comments for non-obvious decisions: code generation + collision retry in `shortener/utils.py`, `302` redirect status + exact-code `404` in `shortener/views.py`, explicit scheme validation in `shortener/serializers.py`, DB-level uniqueness in `shortener/models.py`, and deferred-component/env config notes in `config/settings.py`
- [ ] [T023] Run operational checks with no automated tests: `docker compose up --build`, `docker compose exec web python manage.py migrate`, and `docker compose exec web python manage.py check`, confirming clean startup per `specs/20261217-165106-url-shortener/plan.md`
- [ ] [T024] Perform the final end-to-end manual acceptance walkthrough (submit URL → receive short link → open link → reach original URL) and confirm SC-001–SC-005 from `specs/20261217-165106-url-shortener/spec.md`
