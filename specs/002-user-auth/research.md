# Research: User Authentication & Owned Links

## Existing code exploration

- `config/settings.py`: already has DRF in INSTALLED_APPS, `rest_framework.urls` include, password validators configured, PostgreSQL DB, no `REST_FRAMEWORK` settings block yet.
- `shortener/models.py`: `ShortLink` has `code` (unique, max 16), `original_url` (URLField max 2048), `created_at` (auto_now_add).
- `shortener/views.py`: `ShortLinkCreateView` sets `authentication_classes = []` and `permission_classes = [AllowAny]`; it creates the link and returns `{"code","short_url","original_url"}`.
- `shortener/serializers.py`: `ShortLinkSerializer` validates `url` as http/https absolute URL and is write-only for `url`.
- `shortener/urls.py`: routes `api/links/` and `<str:code>/`.
- `shortener/utils.py`: `generate_code()` uses secrets + base62, unique codes.
- `shortener/migrations/0001_initial.py`: existing ShortLink migration.
- `docker-compose.yml` + `.env`: db + web services, env-var config.
- `config/urls.py`: includes `admin/`, `api-auth/` (DRF browsable/api docs), `shortener.urls`.

## Design decisions and rationale

1. **Auth mechanism = DRF TokenAuthentication (`rest_framework.authtoken`)**
   - Why: built into DRF (no new dependency), stateless, suits an API-only scope, and the spec explicitly mandates it.
   - Alternatives: custom token model/service (rejected: duplicates DRF, more code, more risk); JWT (rejected: extra dependency/library complexity not allowed; session auth requires cookies/UI, out of scope).

2. **User model = Django built-in `auth.User`**
   - Why: already provides username (unique), password (hashed via `set_password` + validators), email.
   - Alternatives: custom User model (rejected: would require a new migration, redefine AUTH_USER_MODEL, duplicate username/email handling; YAGNI).

3. **`ShortLink.owner`: nullable FK to `AUTH_USER_MODEL`**
   - Why: anonymous/pre-existing links must have no owner (spec: anonymous links have no owner and appear in no user's list).
   - Field: `null=True, blank=True, on_delete=CASCADE, related_name="short_links"`.
   - Migration: `0002_shortlink_owner`.
   - Alternatives: required FK (rejected: breaks anonymous creation); storing owner as a plain user id column (rejected: loses FK integrity).

4. **Create endpoint `POST /api/links/` stays public but accepts optional token**
   - Why: FR-005/FR-007 require anonymous creation; FR-006 requires owner assignment when a valid token is present. Implementation approach: remove the hard `authentication_classes = []` so default authentication classes (TokenAuthentication) run; with `AllowAny` permission, a valid token on the request sets `request.user`, and `ShortLink.objects.create(..., owner=request.user)` is used when authenticated.
   - Alternatives: two endpoints (rejected: spec mandates one endpoint with optional auth).

5. **`GET /api/links/mine/` is authenticated-only (`IsAuthenticated`)**
   - Why: FR-008/FR-009. Implement with DRF permission class; unauthenticated requests get 401/403 (DRF defaults via TokenAuthentication when no credentials are provided).
   - Alternative: filter by `owner=request.user` without permission check (rejected: would silently return empty list instead of denying access).

## Risks

- Changing `ShortLinkCreateView.authentication_classes = []` to defaults could accidentally require auth; must keep permission `AllowAny` so anonymous creation still works.
- Token in `Authorization: Token <token>` header; a missing/invalid token on `mine/` must yield a denial (401/403), not a 500.
- Username uniqueness and email validation must produce 400 (not 500) on duplicates.
- Password must never appear in any response (register response shape `{"id","username","email"}`).
- Ordering "newest first": use `created_at` descending (with `code` tiebreak not required).
- Migration must be additive and nullable; no data migration for existing rows (they remain ownerless).

## Constitution compliance notes

- No new dependencies added (authtoken ships with DRF).
- No automated tests added; verification via manual curl steps documented in quickstart.md.
- Rationale for each decision is recorded here and in the spec's "Design Decisions & Rationale" section.
