# Implementation Plan: User Authentication & Owned Links

**Branch**: `20261218-user-auth` | **Date**: 2026-12-18 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/20261218-213851-user-auth/spec.md`

## Summary

Add optional token-based authentication (username/password/email) to the existing Django + DRF URL shortener. Keep `POST /api/links/` public so anonymous shortening continues to work; when a request is authenticated, record the link owner. Add an authenticated endpoint to list the current user's links. Persist users and links in PostgreSQL via existing Django models/migrations.

## Technical Context

**Language/Version**: Python 3.12  
**Primary Dependencies**: Django 6.x, Django REST Framework, `rest_framework.authtoken` (built-in DRF app, no new package), psycopg  
**Storage**: PostgreSQL (source of truth). No Redis.  
**Testing**: None (per constitution). Manual/operational verification only.  
**Target Platform**: Linux server containers via Docker Compose  
**Project Type**: Web service (single Django project, backend only)  
**Performance Goals**: Correctness for small-service scope; no new performance targets  
**Constraints**: No automated tests; no Redis/RabbitMQ/Celery added; anonymous shortening must keep working; passwords never exposed; keep changes minimal/DRF-idiomatic  
**Scale/Scope**: One new owner field on `ShortLink`, 3 auth/list endpoints, small serializer/view additions

## Constitution Check

- **I. Simplicity First**: PASS. Uses Django built-in `User` and DRF built-in token auth; no custom auth framework.
- **II. Fixed, Boring Stack**: PASS. Django + DRF + PostgreSQL + Docker Compose only. Redis/RabbitMQ/Celery not added (no caching/async need).
- **III. API & Domain Clarity**: PASS. Explicit DRF serializers/views; validation at boundary; clear errors.
- **IV. Async & Data Boundaries**: PASS. No background work; PostgreSQL remains source of truth.
- **V. No Automated Tests, But Explain Key Decisions**: PASS. No tests. Key decisions recorded below and in code comments where non-obvious.

**Gate result**: PASS.

## Key Design Decisions

1. **Auth mechanism = DRF TokenAuthentication (`rest_framework.authtoken`)**. *Why*: built-in, simple, stateless, fits API-only scope; no extra dependency.
2. **User model = Django built-in `auth.User`**. *Why*: already provides username/password/email and password hashing; satisfies required fields with zero custom model complexity.
3. **`ShortLink.owner` is nullable FK to `AUTH_USER_MODEL`** (`null=True, blank=True`, `on_delete=CASCADE`). *Why*: preserves existing/anonymous links; explicit ownership when authenticated.
4. **Create endpoint remains public** (`AllowAny`) but uses optional token auth. *Why*: meets "users can also shorten a link without authentication" while associating owner when token is present.
5. **List endpoint is authenticated-only** (`IsAuthenticated`) at `GET /api/links/mine/`. *Why*: clear, separate from public create; returns only `owner=request.user` rows.
6. **No email verification / password reset**. *Why*: out of scope; YAGNI.

## API Contract

### 1) Register
- **Endpoint**: `POST /api/auth/register/`
- **Body**: `{"username":"alice","password":"...","email":"alice@example.com"}`
- **Success**: `201 Created` with `{"id":1,"username":"alice","email":"alice@example.com"}` (no password)
- **Errors**: `400` for missing/invalid/duplicate fields.

### 2) Login (obtain token)
- **Endpoint**: `POST /api/auth/login/`
- **Body**: `{"username":"alice","password":"..."}`
- **Success**: `200 OK` with `{"token":"<token>"}`
- **Errors**: `400` for invalid credentials/missing fields.

### 3) Create short link (existing, behavior preserved)
- **Endpoint**: `POST /api/links/`
- **Auth**: optional. Anonymous allowed; if `Authorization: Token <token>` is valid, link owner is set.
- **Body**: `{"url":"https://example.com"}`
- **Success**: `201 Created` with `{"code","short_url","original_url"}` (unchanged shape).

### 4) List my links
- **Endpoint**: `GET /api/links/mine/`
- **Auth**: required (`Authorization: Token <token>`)
- **Success**: `200 OK` JSON array of `{"code","short_url","original_url","created_at"}` for current user, newest first.
- **Errors**: `401/403` when unauthenticated (DRF default).

### Existing behavior (must remain)
- `GET /<code>/` -> `302` redirect to original URL; unknown -> `404`.
- Invalid URL on create -> `400`, no record created.

## Data Model Change

### `ShortLink` (extend existing)

| Field | Change | Notes |
|-------|--------|-------|
| `owner` | new `ForeignKey(AUTH_USER_MODEL, null=True, blank=True, on_delete=CASCADE, related_name="short_links")` | null for anonymous/pre-existing links |

Migration required: `0002_shortlink_owner`.

## Source Changes (planned)

```text
config/settings.py                 # add rest_framework.authtoken, REST_FRAMEWORK auth config
shortener/models.py                # add nullable owner FK
shortener/migrations/0002_*.py     # schema migration
shortener/serializers.py           # register serializer + my-links list serializer
shortener/views.py                 # register/login views; owner-aware create; my-links list view
shortener/urls.py                  # auth routes + /api/links/mine/
shortener/admin.py                 # show owner in admin (convenience)
README.md                          # manual run/verify notes (if added)
```

## Manual Verification

```bash
docker compose up --build
# migrate runs on container start; if needed:
docker compose exec web python manage.py migrate

# register
curl -i -X POST http://localhost:8000/api/auth/register/ \
  -H 'Content-Type: application/json' \
  -d '{"username":"alice","password":"S3curePass!123","email":"alice@example.com"}'

# login -> capture token
curl -i -X POST http://localhost:8000/api/auth/login/ \
  -H 'Content-Type: application/json' \
  -d '{"username":"alice","password":"S3curePass!123"}'

# anonymous create (should still work)
curl -i -X POST http://localhost:8000/api/links/ \
  -H 'Content-Type: application/json' \
  -d '{"url":"https://example.com/anon"}'

# authenticated create (stores owner)
curl -i -X POST http://localhost:8000/api/links/ \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Token <TOKEN>' \
  -d '{"url":"https://example.com/mine"}'

# list my links (should include only authenticated user's link)
curl -i http://localhost:8000/api/links/mine/ \
  -H 'Authorization: Token <TOKEN>'

# unauthenticated list (should be 401)
curl -i http://localhost:8000/api/links/mine/
```

Also confirm existing redirect/404/invalid-URL behaviors still hold.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| (none) | N/A | N/A |
