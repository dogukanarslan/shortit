# Feature Specification: Public Link Directory

**Feature Branch**: `003-public-link-directory`

**Created**: 2027-01-01

**Status**: Draft

**Input**: User description: "Make users see all created endpoints. There will be a public and private feature eventually but don't implement it for now. Users can create a link and other users can see how created the link, created at date, and the link itself."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Browse all created links (Priority: P1)

Any visitor can view a directory of all short links that have been created, without signing in. The directory helps users discover links and verify who created each one.

**Why this priority**: Making created links visible to everyone is the core value of this feature.

**Independent Test**: Create links as multiple users and anonymously, then open the directory as an unauthenticated visitor and confirm every created link is represented.

**Acceptance Scenarios**:

1. **Given** one or more links have been created, **When** a visitor opens the link directory, **Then** the visitor sees every created link in the directory.
2. **Given** links were created by different users, **When** a visitor views the directory, **Then** each link identifies its creator.
3. **Given** a link was created anonymously, **When** a visitor views the directory, **Then** the link identifies that it was created anonymously rather than displaying a misleading user.

---

### User Story 2 - Inspect link details (Priority: P1)

A visitor can see the short link, the original destination, the creator, and the creation date for each directory entry.

**Why this priority**: These details are the information users need to understand and use a listed link.

**Independent Test**: Create a known link, view the directory, and compare its displayed details with the creation result and creator account.

**Acceptance Scenarios**:

1. **Given** a listed link exists, **When** a visitor views its entry, **Then** the entry includes a usable short link, its original destination, its creator, and its creation date.
2. **Given** a visitor selects a listed short link, **When** the link is opened, **Then** the visitor is redirected to the stored original destination.
3. **Given** a link has just been created, **When** the directory is refreshed, **Then** the new link appears with its creator and creation date.

---

### User Story 3 - Continue creating links (Priority: P2)

A visitor or signed-in user can continue creating short links as before, and newly created links become visible in the public directory.

**Why this priority**: Directory visibility must not disrupt the existing shortening flow.

**Independent Test**: Create a valid link both anonymously and while signed in, then verify each appears in the directory with the appropriate creator information.

**Acceptance Scenarios**:

1. **Given** a visitor submits a valid destination, **When** the link is created, **Then** creation succeeds and the new link is visible in the directory as anonymous.
2. **Given** a signed-in user submits a valid destination, **When** the link is created, **Then** creation succeeds and the new link is visible with that user's identity.
3. **Given** a visitor submits an invalid destination, **When** the request is processed, **Then** no directory entry is created.

### Edge Cases

- If no links have been created, the directory shows an empty state rather than an error.
- If a link has no associated account, the creator is shown as “Anonymous”.
- Links created before creator tracking was available are included and shown as anonymous.
- The directory orders entries from newest to oldest so recent links are easy to find.
- A malformed or unknown short link still returns the existing not-found behavior and does not expose unrelated link details.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST provide a directory that any visitor can view without authentication.
- **FR-002**: The directory MUST include every created short link, including links created anonymously and links created by signed-in users.
- **FR-003**: Each directory entry MUST identify the creator by their username when an account is associated with the link.
- **FR-004**: Each directory entry MUST identify links without an associated account as “Anonymous”.
- **FR-005**: Each directory entry MUST display the usable short link, the original destination, and the date and time the link was created.
- **FR-006**: The directory MUST order entries from most recently created to least recently created.
- **FR-007**: The system MUST make a newly created link available in the directory after successful creation.
- **FR-008**: The existing link creation behavior MUST remain available to both visitors and signed-in users.
- **FR-009**: The existing short-link redirect behavior MUST remain unchanged for listed links.
- **FR-010**: The directory MUST not provide private/public visibility controls, link editing, or link deletion in this feature.
- **FR-011**: If no links exist, the directory MUST show an empty result rather than an error.
- **FR-012**: The directory MUST NOT expose a creator identity for a link that has no associated account.

### Key Entities *(include if feature involves data)*

- **Short Link**: A shortened destination that can be opened by visitors, including its short link, original destination, and creation date.
- **Creator**: The account associated with a short link, or the “Anonymous” designation when no account is associated.
- **Public Link Directory**: The collection of all short links and the creator and timing details displayed for each one.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of successfully created links appear in the public directory after the next directory refresh.
- **SC-002**: 100% of directory entries display the short link, original destination, creator designation, and creation date.
- **SC-003**: Visitors can open the directory and identify a link's creator and creation date without signing in.
- **SC-004**: 100% of anonymous links are labeled “Anonymous” and never attributed to another account.
- **SC-005**: 100% of existing valid link-creation and redirect flows continue to succeed after the directory is available.
- **SC-006**: A visitor viewing the directory sees the newest created link before older links.

## Assumptions

- The current account identity, represented by username, is sufficient for creator attribution.
- Existing anonymous links remain valid and are included as anonymous entries.
- “All created links” means all links currently retained by the service; retention, expiration, pagination, search, and filtering are outside this feature.
- The directory is read-only in this feature.
- Public visibility is intentional for the initial release; privacy controls may be added in a later feature but are not included now.
