# Data Model: Public Link Directory

## ShortLink

Existing durable entity representing a shortened destination.

| Field | Type/meaning | Public directory behavior |
|---|---|---|
| `code` | Unique short code | Used to construct the usable short URL |
| `original_url` | Validated HTTP/HTTPS destination | Returned unchanged as the original destination |
| `created_at` | Creation timestamp | Returned for display and ordering |
| `owner` | Optional user relationship | Username is returned when present; otherwise creator is `Anonymous` |

### Relationships

- A `ShortLink` may belong to zero or one user.
- A user may own many short links.
- Ownerless links are valid legacy/anonymous records and remain in the public collection.

### Validation and ordering

- Only persisted, valid `ShortLink` records appear.
- Results are ordered by `created_at` descending.
- No new fields, state transitions, or migration are required for this feature.
- The creator value is derived at read time from `owner.username`, with the
  fixed fallback `Anonymous`.
