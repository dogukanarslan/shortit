# Quickstart: Manual Verification

Run the stack (db + web):

```bash
docker compose up -d --build
```

Then verify manually with curl (base URL `http://localhost:8000`).

## 1) Register

```bash
curl -s -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"s3curePass!","email":"alice@example.com"}'
```

Expected: `201 Created` with `{"id":1,"username":"alice","email":"alice@example.com"}` (no password).

Errors (all `400`): missing field, invalid email, duplicate username (e.g. register `alice` again).

## 2) Login (get token)

```bash
curl -s -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"s3curePass!"}'
```

Expected: `200 OK` with `{"token":"<token>"}`. Wrong password/username or missing fields -> `400`.

## 3) Create a short link anonymously (no auth header)

```bash
curl -s -X POST http://localhost:8000/api/links/ \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com"}'
```

Expected: `201 Created` with `{"code":"...","short_url":"http://localhost:8000/<code>/","original_url":"https://example.com"}`. The link has no owner.

## 4) Create a short link with a valid token

```bash
curl -s -X POST http://localhost:8000/api/links/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Token <token>" \
  -d '{"url":"https://example.org"}'
```

Expected: same response shape as step 3; this link is owned by `alice`.

Invalid/missing token on the create endpoint must not fail the request (anonymous behavior preserved); the link then has no owner.

## 5) List my links (auth required)

```bash
curl -s http://localhost:8000/api/links/mine/ -H "Authorization: Token <token>"
```

Expected: `200 OK` JSON array of `{"code","short_url","original_url","created_at"}` for links owned by `alice`, newest first. A user with no links gets `[]`.

Unauthenticated request (no token):

```bash
curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/api/links/mine/
```

Expected: `401` or `403` (DRF default). An invalid token also yields a denial (not a 500).

## 6) Preserved behaviors

- Invalid URL to create: `400` with validation error, no link created.
- Unknown code: requesting `/<unknown>/` -> `404`.

## Notes

- No automated tests per constitution; all checks above are manual.
- Data (including token and user rows) persists in the PostgreSQL volume from `docker compose up`.
