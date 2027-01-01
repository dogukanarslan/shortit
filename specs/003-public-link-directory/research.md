# Research: Public Link Directory

## Decision: Use `GET /api/links/` for the public directory

- **Rationale**: The existing resource already uses `/api/links/` for link
  creation. Adding the safe, read-only GET operation to that resource is the
  clearest REST shape and avoids introducing a second endpoint for the same
  collection. The existing POST behavior remains unchanged.
- **Alternatives considered**:
  - `GET /api/links/all/`: rejected as redundant and less resource-oriented.
  - `GET /api/links/public/`: rejected because visibility controls are explicitly
    out of scope and the initial directory is simply the public collection.

## Decision: Return a dedicated read representation

- **Rationale**: The creation serializer accepts a write-only `url` field and
  does not represent ownership or timestamps. A dedicated list representation
  can expose only the required read fields: `code`, `short_url`,
  `original_url`, `created_at`, and `creator`.
- **Alternatives considered**:
  - Reuse the creation serializer: rejected because it cannot express creator
    attribution and timestamp cleanly.
  - Return raw model fields: rejected because public output should have an
    explicit stable contract and a computed short URL.

## Decision: Represent ownerless links as `Anonymous`

- **Rationale**: Existing links may have no owner, and the specification
  requires that they remain visible without being attributed to a real account.
  A fixed label is clear to clients and prevents null or misleading identity
  values.
- **Alternatives considered**:
  - Omit ownerless links: rejected because all retained links must be listed.
  - Return a null creator: rejected because the user-facing requirement calls
    for an explicit anonymous designation.

## Decision: Keep ordering newest first and avoid pagination for this slice

- **Rationale**: The specification explicitly requires newest-first ordering and
  says all retained links should be visible. The current application scope does
  not require pagination or filtering.
- **Alternatives considered**:
  - Add pagination: deferred because it changes the response contract and is
    outside the requested feature.
  - Add search/filtering: deferred as unrelated scope.
