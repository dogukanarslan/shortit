# Feature Specification: URL Shortener

**Feature Directory**: `specs/20261217-165106-url-shortener`  
**Created**: 2026-12-17  
**Status**: Draft  
**Input**: User description: "Users submit a long URL and receive a short link. Opening it redirects to the original. Reject invalid URLs and return 404 for unknown codes. No authentication, caching, or analytics yet."

## Overview

Provide a minimal URL shortening service that lets anyone create a short link for a valid URL and use that short link to be redirected to the original destination. The feature focuses on the core create-and-redirect flow with clear error handling; authentication, caching, and analytics are explicitly out of scope.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Create a short link (Priority: P1)

A user submits a long URL and receives a short link they can copy and share.

**Why this priority**: Link creation is the core value of the feature; without it there is nothing to redirect.

**Independent Test**: Submit a valid URL to the creation flow and verify a short link is returned that references a unique short code.

**Acceptance Scenarios**:

1. **Given** a valid absolute HTTP or HTTPS URL, **When** the user submits it for shortening, **Then** the system returns a short link containing a unique short code.
2. **Given** a short link was created for a URL, **When** the same creation result is inspected, **Then** the short code is non-empty and suitable for use in a URL path.
3. **Given** two different valid URLs are submitted, **When** both are shortened, **Then** each receives a distinct short code.

---

### User Story 2 - Redirect to the original URL (Priority: P1)

A visitor opens a short link and is redirected to the original long URL.

**Why this priority**: Redirection delivers the end-user value of a shortened link.

**Independent Test**: Create a short link, request it by its code, and verify the response redirects to the original URL.

**Acceptance Scenarios**:

1. **Given** an existing short code for a valid URL, **When** a visitor opens the short link, **Then** the system redirects them to the original URL.
2. **Given** an existing short code, **When** the redirect is performed, **Then** the destination matches the exact URL originally submitted (no unintended alteration).

---

### User Story 3 - Handle invalid or unknown links (Priority: P2)

A user receives clear feedback when submitting an invalid URL or when visiting a short link that does not exist.

**Why this priority**: Prevents bad data and confusing behavior; keeps the system predictable.

**Independent Test**: Submit invalid inputs and request unknown codes, then verify rejection/404 responses.

**Acceptance Scenarios**:

1. **Given** an input that is not a valid absolute HTTP/HTTPS URL, **When** the user submits it for shortening, **Then** the system rejects the request with a clear validation error and does not create a short link.
2. **Given** a short code that does not exist, **When** a visitor opens the corresponding short link, **Then** the system responds with a 404 Not Found.
3. **Given** an invalid URL submission was rejected, **When** the user later submits a valid URL, **Then** the system accepts it and returns a short link.

---

### Edge Cases

- Empty input or whitespace-only input is rejected as invalid.
- URLs missing a scheme (e.g., `example.com/path`) are rejected; only absolute `http://` or `https://` URLs are accepted.
- URLs with unsupported schemes (e.g., `ftp://`, `javascript:`) are rejected.
- Very long but otherwise valid URLs are accepted as long as they are valid URLs.
- Duplicate submissions of the same long URL may create a new short code (deduplication is not required for this version).
- Short codes are treated as opaque identifiers; an unknown or malformed code results in 404.
- Redirect behavior applies only to existing codes; no redirect is performed for unknown codes.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST allow any user to submit a long URL for shortening without requiring authentication.
- **FR-002**: System MUST validate submitted input and accept only well-formed absolute URLs using the `http` or `https` scheme.
- **FR-003**: System MUST reject invalid URL submissions with a clear validation error response and MUST NOT create or persist a short link for invalid input.
- **FR-004**: System MUST generate a unique short code for each accepted URL and persist the mapping between the short code and the original URL.
- **FR-005**: System MUST return a short link to the user after a successful creation that can be used to reach the redirect endpoint for that code.
- **FR-006**: System MUST redirect requests for an existing short code to the original URL.
- **FR-007**: System MUST respond with HTTP 404 Not Found when a requested short code does not exist.
- **FR-008**: System MUST preserve the original submitted URL exactly for redirection (no unintended modification).
- **FR-009**: System MUST handle unknown codes safely (no crash, no redirect to an unintended destination).

### Key Entities *(include if feature involves data)*

- **Short Link**: A persisted mapping identified by a unique short code. Key attributes: short code (unique, opaque), original URL (validated absolute HTTP/HTTPS URL), creation time.
- **Original URL**: The destination address provided by the user. Must be a valid absolute `http` or `https` URL.

### Assumptions

- The service is publicly accessible; no user accounts, permissions, or ownership model are required.
- A short link is considered valid if its code exists in persisted storage.
- "Invalid URL" means malformed or not an absolute `http`/`https` URL; no additional content safety or domain allow/deny rules are applied in this version.
- Creating multiple short codes for the same original URL is acceptable.
- No caching, rate limiting, analytics, link expiration, or custom aliases are included in this version.

### Out of Scope

- Authentication or authorization.
- Caching.
- Analytics, click tracking, or reporting.
- Custom short codes/aliases, link editing, expiration, or deletion.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of valid absolute `http`/`https` URL submissions result in a returned short link with a unique code.
- **SC-002**: 100% of requests to existing short codes redirect to the exact original URL.
- **SC-003**: 100% of invalid URL submissions are rejected with a validation error and create no stored short link.
- **SC-004**: 100% of requests for unknown short codes return a 404 Not Found response.
- **SC-005**: A user can complete the primary flow (submit URL → receive short link → open link → reach original URL) successfully on first attempt using a valid URL.
