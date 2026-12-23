# Feature Specification: User Authentication & Owned Links

**Feature Directory**: `specs/20261218-213851-user-auth`  
**Created**: 2026-12-18  
**Status**: Draft  
**Input**: User description: "Add authentication. The only necessary fields are username, password, and email. Users can also shorten a link without authentication. If they authenticate, they can list the links that they previosly shortened and find later."

## Overview

Add optional user authentication to the URL shortener. Anyone can still shorten a link without signing in. Users who register and authenticate can view a list of links they previously shortened so they can find them later. Authentication requires only username, password, and email.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Register and sign in (Priority: P1)

A user creates an account with a username, password, and email, then signs in so the system can recognize them.

**Why this priority**: Authentication is the foundation for owning and listing links.

**Independent Test**: Register a new user with username/password/email, then sign in with those credentials and confirm an authenticated session/token is returned.

**Acceptance Scenarios**:

1. **Given** a username, password, and email that are not already used, **When** the user registers, **Then** the system creates the account and returns a success response without exposing the password.
2. **Given** an existing registered account, **When** the user signs in with valid credentials, **Then** the system returns authentication credentials (token) that can be used for authenticated requests.
3. **Given** invalid registration input (missing field, invalid email, or duplicate username), **When** the user submits it, **Then** the system rejects the request with a clear validation error and does not create an account.

---

### User Story 2 - Shorten links with or without authentication (Priority: P1)

A visitor can shorten a link without authentication. An authenticated user can also shorten a link, and that link is associated with their account.

**Why this priority**: Preserves the existing core value (anonymous shortening) while enabling ownership.

**Independent Test**: Create a short link without auth and confirm it succeeds; create a short link with a valid auth token and confirm it succeeds and is associated with that user.

**Acceptance Scenarios**:

1. **Given** no authentication, **When** a user submits a valid URL to shorten, **Then** the system creates and returns a short link exactly as before.
2. **Given** a valid authenticated user, **When** they submit a valid URL to shorten, **Then** the system creates and returns a short link and records that user as the link owner.
3. **Given** an invalid URL, **When** any user (anonymous or authenticated) submits it, **Then** the system rejects it with a validation error and creates no link.

---

### User Story 3 - List my shortened links (Priority: P2)

An authenticated user can view the links they previously shortened.

**Why this priority**: Delivers the user-stated benefit of authentication ("find later").

**Independent Test**: Authenticate as a user who has created links, request "my links", and confirm only that user's links are returned.

**Acceptance Scenarios**:

1. **Given** an authenticated user with previously shortened links, **When** they request their links, **Then** the system returns a list of those links (including the short code/link and original URL) most recent first.
2. **Given** an authenticated user with no links, **When** they request their links, **Then** the system returns an empty list.
3. **Given** an unauthenticated request, **When** someone requests "my links", **Then** the system denies access with an authentication/authorization error.
4. **Given** two different users who each shortened links, **When** either user requests their links, **Then** they see only their own links.

---

### Edge Cases

- Duplicate username on registration is rejected with a clear error.
- Missing username, password, or email on registration is rejected.
- Invalid email format is rejected.
- Anonymous link creation remains fully functional (no auth required).
- Links created before authentication existed (or created anonymously) have no owner and do not appear in any user's list.
- Invalid or missing auth token on the "my links" endpoint results in denied access (not a 500).
- Unknown short codes still return 404; invalid URLs still return 400 (existing behavior preserved).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST allow a user to register with `username`, `password`, and `email` (and no other required fields).
- **FR-002**: System MUST validate registration input: required fields present, valid email format, unique username; reject invalid input with clear errors.
- **FR-003**: System MUST store passwords securely (hashed) and MUST NOT expose passwords in responses.
- **FR-004**: System MUST allow a registered user to authenticate (sign in) using their credentials and receive an authentication credential for subsequent requests.
- **FR-005**: System MUST allow anonymous (unauthenticated) users to create short links, preserving existing behavior.
- **FR-006**: System MUST associate a newly created short link with the authenticated user when the create request is authenticated.
- **FR-007**: System MUST NOT require authentication for the link creation endpoint.
- **FR-008**: System MUST provide an authenticated endpoint for a user to list only the short links they previously created.
- **FR-009**: System MUST deny access to the "my links" list for unauthenticated requests.
- **FR-010**: System MUST preserve existing behaviors: valid URL creates short link, invalid URL returns 400, unknown code returns 404, original URL preserved exactly.

### Key Entities *(include if feature involves data)*

- **User**: An account identified by unique `username`, with `email` and a securely stored `password`.
- **Short Link**: Existing entity extended with an optional owner reference. Attributes: short code (unique), original URL, creation time, owner (optional, null for anonymous links).

### Assumptions

- "Authentication" is satisfied by token-based API authentication suitable for this API (simple, stateless). No session UI is required.
- Email is required but email verification (confirmation emails) is out of scope.
- Password reset/change, profile editing, and account deletion are out of scope.
- Listing returns the user's own links; no pagination required for this initial slice (can be added later if needed).
- Anonymous-created links remain ownerless.

### Out of Scope

- Email verification, password reset, or social login.
- Permissions/roles beyond "authenticated user owns their links".
- Caching, analytics, rate limiting.
- Link editing/deletion.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A user can register with username/password/email and then sign in successfully on first attempt with valid credentials.
- **SC-002**: 100% of anonymous valid-URL shorten requests still succeed and return a short link.
- **SC-003**: 100% of authenticated valid-URL shorten requests create a link associated with that user.
- **SC-004**: An authenticated user listing their links sees exactly their own links and no other user's links.
- **SC-005**: Unauthenticated requests to the "my links" endpoint are denied 100% of the time.
- **SC-006**: Existing behaviors remain intact: invalid URLs return 400 with no link created; unknown codes return 404.

## API Contract

### 1) Register

- **Endpoint**: `POST /api/auth/register/`
- **Body** (JSON): `{"username": "...", "password": "...", "email": "..."}`
- **Success**: `201 Created` with `{"id":1,"username":"alice","email":"alice@example.com"}` (no password)
- **Errors**: `400` for missing fields, invalid email, or duplicate username.

### 2) Login (obtain token)

- **Endpoint**: `POST /api/auth/login/`
- **Body** (JSON): `{"username": "...", "password": "..."}`
- **Success**: `200 OK` with `{"token": "<token>"}`
- **Errors**: `400` for invalid credentials or missing fields.

### 3) Create short link (existing, behavior preserved)

- **Endpoint**: `POST /api/links/`
- **Auth**: optional. Anonymous allowed; if `Authorization: Token <token>` is valid, the link owner is set.
- **Body**: `{"url": "..."}`
- **Success**: `201 Created` with `{"code","short_url","original_url"}` (unchanged shape).

### 4) List my links

- **Endpoint**: `GET /api/links/mine/`
- **Auth**: required (`Authorization: Token <token>`)
- **Success**: `200 OK` JSON array of `{"code","short_url","original_url","created_at"}` for the current user, newest first.
- **Errors**: `401/403` when unauthenticated (DRF default).

## Data Model Change

### `ShortLink` (extended)

| Field | Change | Notes |
|-------|--------|-------|
| `owner` | new nullable FK to `AUTH_USER_MODEL` (`null=True, blank=True`, `on_delete=CASCADE`, `related_name="short_links"`) | null for anonymous/pre-existing links |

Notes: Anonymous-created links have no owner and do not appear in any user's list. Migration required: `0002_shortlink_owner`.

## Design Decisions & Rationale

1. **Auth mechanism = DRF TokenAuthentication (`rest_framework.authtoken`)**. *Why*: built-in, simple, stateless, fits the API-only scope; no new dependency.
2. **User model = Django built-in `auth.User`**. *Why*: already provides username/password/email and password hashing; satisfies required fields with zero custom model complexity.
3. **`ShortLink.owner` is a nullable FK to `AUTH_USER_MODEL`**. *Why*: preserves existing/anonymous links; explicit ownership when authenticated.
4. **Create endpoint remains public (`AllowAny`) but accepts optional token auth**. *Why*: meets "users can also shorten a link without authentication" while associating the owner when a token is present.
5. **List endpoint is authenticated-only (`IsAuthenticated`) at `GET /api/links/mine/`**. *Why*: clear, separate from public create; returns only `owner=request.user` rows.
6. **No email verification / password reset**. *Why*: out of scope; YAGNI.
