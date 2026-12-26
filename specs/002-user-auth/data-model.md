# Data Model

## User

Uses Django's built-in `auth.User` (via `AUTH_USER_MODEL`), which already provides:

| Attribute | Type / Notes |
|-----------|---------------|
| `id` | Auto-incrementing primary key |
| `username` | CharField, unique; required for login |
| `password` | CharField, stored hashed (`set_password`); never exposed in API responses |
| `email` | CharField (not unique per spec; registration requires a valid email format) |

No custom User model is defined (rationale: avoids new migration and AUTH_USER_MODEL churn).

## ShortLink (extended)

Existing model, extended with an owner FK:

| Field | Type / Notes |
|-------|---------------|
| `code` | CharField(max_length=16), unique (DB unique index guards concurrent code generation) |
| `original_url` | URLField(max_length=2048), stored unchanged (no normalization) |
| `created_at` | DateTimeField(auto_now_add=True) |
| `owner` | Nullable FK to `AUTH_USER_MODEL`; `null=True, blank=True`, `on_delete=CASCADE`, `related_name="short_links"` |

- `owner is null` for anonymous-created links (including links created before this feature).
- Anonymous-created links have no owner and do not appear in any user's "my links" list.

## Migration

New migration: `shortener/migrations/0002_shortlink_owner.py` — adds the nullable `owner` FK to `ShortLink`. It is additive only; existing rows keep `owner = NULL`.

- User tables (`auth_user`, `authtoken_token`) are created by the built-in Django/authtoken migrations.
