# Public Links List Contract

## Request

```http
GET /api/links/
```

Authentication is optional and not required. The response includes all retained
short links, regardless of whether they were created anonymously or by a signed
in user.

## Success response

Status: `200 OK`

```json
[
  {
    "code": "abc123",
    "short_url": "http://localhost:8000/abc123/",
    "original_url": "https://example.com",
    "created_at": "2027-01-01T12:00:00Z",
    "creator": "alice"
  },
  {
    "code": "xyz789",
    "short_url": "http://localhost:8000/xyz789/",
    "original_url": "https://example.org",
    "created_at": "2027-01-01T11:00:00Z",
    "creator": "Anonymous"
  }
]
```

## Field rules

- `code`: persisted short code.
- `short_url`: absolute usable URL for the short code.
- `original_url`: original validated destination.
- `created_at`: timezone-aware creation timestamp.
- `creator`: owner username, or exactly `Anonymous` when no owner exists.
- Entries are ordered newest first.
- An empty collection returns `[]` with `200 OK`.

## Compatibility

- `POST /api/links/` remains public and keeps its existing request and response
  behavior.
- `GET /api/links/mine/` remains authenticated and keeps its existing
  user-scoped behavior.
- `GET /<code>/` keeps its existing redirect behavior.
