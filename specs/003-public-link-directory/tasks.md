---

description: "Task list for the public link directory feature"
---

# Tasks: Public Link Directory

**Input**: Design documents from `/specs/003-public-link-directory/`

**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`,
`contracts/links-list.md`, and `quickstart.md`

**Tests**: No automated test tasks are included. The project constitution
requires manual/operational verification instead.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm the existing project structure and feature contract before
editing runtime code.

- [ ] T001 Review `specs/003-public-link-directory/plan.md`, `research.md`, `data-model.md`, and `contracts/links-list.md` and record the implementation decisions to follow in `shortener/`
- [ ] T002 [P] Confirm the existing `ShortLink.owner` relationship and migrations in `shortener/models.py` and `shortener/migrations/` support both owned and ownerless links without a schema change
- [ ] T003 [P] Confirm the existing `/api/links/` route and public POST behavior in `shortener/urls.py` and `shortener/views.py` before adding GET behavior

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Establish the shared read contract needed by all user stories.

**Checkpoint**: Existing link creation, authentication, and redirect behavior are
understood and no migration or new dependency is required.

- [ ] T004 Define the public list response fields and ownerless fallback in `shortener/serializers.py` according to `specs/003-public-link-directory/contracts/links-list.md`, including `ShortLink.code`, `ShortLink.original_url`, `ShortLink.created_at`, and `ShortLink.owner` as defined in `specs/003-public-link-directory/data-model.md`
- [ ] T005 [P] Add a manual verification checklist for the public list contract to `specs/003-public-link-directory/quickstart.md` if implementation-specific invocation details are needed

---

## Phase 3: User Story 1 - Browse All Created Links (Priority: P1) 🎯 MVP

**Goal**: Allow any visitor to retrieve every retained short link in newest-first
order without authentication.

**Independent Test**: Create one anonymous link and one owned link, request
`GET /api/links/` without credentials, and confirm both entries are returned in
newest-first order.

### Implementation for User Story 1

- [ ] T006 [US1] Implement the public GET collection behavior in `shortener/views.py` so `GET /api/links/` queries all retained `ShortLink` records and orders them by `created_at` descending, citing `ShortLink.created_at` in `specs/003-public-link-directory/data-model.md`
- [ ] T007 [US1] Preserve public access for the list operation and preserve the existing POST operation in `shortener/views.py`, with no authentication requirement for GET and no change to existing create validation
- [ ] T008 [US1] Wire the GET collection behavior through the existing `/api/links/` route in `shortener/urls.py` without changing `/api/links/mine/` or `/<code>/`
- [ ] T009 [US1] Handle the empty collection in `shortener/views.py` by returning the contract’s empty JSON array with `200 OK`

**Checkpoint**: User Story 1 is independently functional when an unauthenticated
visitor can retrieve all links, including an empty collection.

---

## Phase 4: User Story 2 - Inspect Link Details (Priority: P1)

**Goal**: Show the short link, original destination, creator identity or
anonymous designation, and creation timestamp for every public entry.

**Independent Test**: Retrieve `GET /api/links/` after creating links as a user
and anonymously, then verify every response entry matches
`contracts/links-list.md`.

### Implementation for User Story 2

- [ ] T010 [US2] Complete the public read serializer in `shortener/serializers.py` with `code`, `short_url`, `original_url`, `created_at`, and `creator` fields, citing `ShortLink.code`, `ShortLink.original_url`, and `ShortLink.created_at` in `specs/003-public-link-directory/data-model.md`
- [ ] T011 [US2] Derive `creator` from `ShortLink.owner.username` and return exactly `Anonymous` when `ShortLink.owner` is absent, citing `ShortLink.owner` in `specs/003-public-link-directory/data-model.md`
- [ ] T012 [US2] Build each `short_url` from the current request and the persisted `ShortLink.code` in `shortener/views.py`, preserving the absolute URL shape defined in `specs/003-public-link-directory/contracts/links-list.md`
- [ ] T013 [US2] Confirm the public list representation does not expose account details beyond the username and does not attribute ownerless records to an account in `shortener/serializers.py`

**Checkpoint**: User Story 2 is independently functional when each entry has all
required fields and anonymous links are safely labeled.

---

## Phase 5: User Story 3 - Continue Creating Links (Priority: P2)

**Goal**: Keep anonymous and authenticated link creation and redirect behavior
working while making newly created links appear in the public directory.

**Independent Test**: Create one valid anonymous link and one valid authenticated
link through the existing POST operation, retrieve the public list, and open
both returned short URLs.

### Implementation for User Story 3

- [ ] T014 [US3] Verify in `shortener/views.py` that the existing create flow still stores anonymous links with no owner and authenticated links with the request user, citing `ShortLink.owner` in `specs/003-public-link-directory/data-model.md`
- [ ] T015 [US3] Verify in `shortener/views.py` that invalid URL submissions still fail before persistence and therefore do not appear in the public list
- [ ] T016 [US3] Verify in `shortener/views.py` and `shortener/urls.py` that listed short URLs continue redirecting to their matching `ShortLink.original_url`, citing `ShortLink.original_url` in `specs/003-public-link-directory/data-model.md`

**Checkpoint**: User Story 3 is independently functional when existing creation
and redirect flows work and their results appear in the public list.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Document and manually validate the complete feature.

- [ ] T017 [P] Update the API table and authentication notes in `README.md` to document public `GET /api/links/` while retaining the existing POST and authenticated `/mine/` descriptions
- [ ] T018 Run every scenario in `specs/003-public-link-directory/quickstart.md` against the running service and record any implementation corrections in the relevant `shortener/` file
- [ ] T019 [P] Review `shortener/serializers.py`, `shortener/views.py`, and `shortener/urls.py` for unnecessary abstractions, unintended permission changes, and consistency with the public contract

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies; can start immediately.
- **Foundational (Phase 2)**: Depends on Setup; blocks runtime implementation.
- **User Story 1 (Phase 3)**: Depends on Foundational; delivers the MVP list.
- **User Story 2 (Phase 4)**: Depends on the public list behavior from US1 because it defines the response representation consumed by that list.
- **User Story 3 (Phase 5)**: Depends on US1 and US2 for end-to-end visibility checks, while preserving existing behavior.
- **Polish (Phase 6)**: Depends on all selected user stories.

### User Story Dependencies

- **US1 (P1)**: No user-story dependency after Phase 2.
- **US2 (P1)**: Builds on US1’s list operation; independently validates the complete response details.
- **US3 (P2)**: Builds on US1/US2 for visibility verification; does not change their public contract.

### Parallel Opportunities

- T002 and T003 can run in parallel during Setup.
- T004 and T005 can run in parallel during Foundational work.
- T017 and T019 can run in parallel after runtime implementation is complete.
- Manual validation in T018 should run after T006–T016 and can be performed independently of documentation review.

## Parallel Example: User Story 1

```text
Task T006: Implement public GET collection behavior in shortener/views.py
Task T008: Wire the collection behavior through shortener/urls.py
```

T008 should be applied after T006’s view name and method shape are settled; it
is listed as an example of parallel preparation only when the route target is
already agreed.

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1 and Phase 2.
2. Complete T006–T009.
3. Run the independent US1 check with anonymous and owned links.
4. Stop and validate before adding additional presentation details.

### Incremental Delivery

1. Add US1 to expose the complete public collection.
2. Add US2 to lock down creator and link details.
3. Add US3 to verify creation and redirect compatibility.
4. Complete documentation and quickstart validation.

## Format Validation

All implementation tasks use the required `- [ ] T### [P?] [US#?]`
checklist format, include sequential IDs, and name the relevant file path.
