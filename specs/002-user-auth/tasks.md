---
description: "Task list for the User Authentication & Owned Links feature"
---

# Tasks: User Authentication & Owned Links

**Input**: Design documents from `/specs/002-user-auth/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: none — the constitution forbids automated tests, so no test tasks are included.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 [P] Confirm the existing project structure (config/, shortener/, manage.py, requirements.txt) matches the layout in plan.md
- [x] T002 [P] Record the baseline behavior of the existing public endpoints (shortener/urls.py, shortener/views.py) for later manual regression checks

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T003 [P] Add `rest_framework.authtoken` to `INSTALLED_APPS` in config/settings.py
- [x] T004 [P] Add a `REST_FRAMEWORK` settings block in config/settings.py with `DEFAULT_AUTHENTICATION_CLASSES` set to `rest_framework.authentication.TokenAuthentication`
- [x] T005 [P] Extend `ShortLink` in shortener/models.py with the nullable owner FK (`null=True, blank=True`, `on_delete=CASCADE`, `related_name="short_links"`) and create shortener/migrations/0002_shortlink_owner.py (additive only; existing rows keep `owner = NULL`)

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Register and Sign In (Priority: P1) 🎯 MVP

**Goal**: A user can register with username/password/email and then sign in to receive a token.

**Independent Test**: Register a new user with username/password/email, then sign in with those credentials and confirm an authenticated session/token is returned.

### Implementation for User Story 1

- [x] T006 [US1] Create the registration view (POST /api/auth/register/) in shortener/auth_views.py: require username, password, and email; validate email format and unique username; create the user with a securely hashed password (`set_password`); return 201 with `{"id","username","email"}` (no password); reject invalid input with 400
- [x] T007 [US1] Create the login view (POST /api/auth/login/) in shortener/auth_views.py: authenticate the submitted username/password against the built-in `auth.User`; return 200 with `{"token": "<token>"}` using `rest_framework.authtoken.models.Token`; reject invalid or missing credentials with 400
- [x] T008 [US1] Add URL routes for the auth endpoints in shortener/urls.py: `api/auth/register/` and `api/auth/login/`

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Shorten Links with or without Authentication (Priority: P1)

**Goal**: A visitor can shorten a link without authentication; an authenticated user can also shorten a link, and that link is associated with their account.

**Independent Test**: Create a short link without auth and confirm it succeeds; create a short link with a valid auth token and confirm it succeeds and is associated with that user.

### Implementation for User Story 2

- [x] T009 [US2] Update `ShortLinkCreateView` in shortener/views.py: keep `permission_classes = [AllowAny]` (anonymous creation must keep working) but allow the default TokenAuthentication classes to run so a valid `Authorization: Token <token>` sets `request.user`; set the new link's `owner` to `request.user` when a valid token is present, leave it `NULL` for anonymous requests; keep the existing response shape (`code`, `short_url`, `original_url`) and the 400 behavior for invalid URLs (no link created)
- [x] T010 [US2] Review shortener/serializers.py: confirm `ShortLinkSerializer` still validates `url` as an absolute http/https URL (write-only for `url`) and its read-only response fields (`code`, `short_url`, `original_url`) are unchanged for the create endpoint

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - List My Links (Priority: P2)

**Goal**: An authenticated user can view only the short links they previously created, most recent first.

**Independent Test**: Authenticate as a user who has created links, request "my links", and confirm only that user's links are returned.

### Implementation for User Story 3

- [x] T011 [US3] Create the "my links" view (GET /api/links/mine/) in shortener/views.py with `IsAuthenticated` permission: return only links with `owner=request.user`, newest first (created_at descending), with fields `code`, `short_url`, `original_url`, `created_at`; unauthenticated or invalid-token requests must be denied (401/403), not a 500
- [x] T012 [US3] Add the route for `api/links/mine/` in shortener/urls.py, listed before the `<str:code>/` route so the API path is never treated as a code
- [x] T013 [US3] Update shortener/serializers.py if needed so the "my links" response exposes exactly `code`, `short_url`, `original_url`, `created_at` (per contracts/api.md); do not change the create endpoint's response shape

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T014 [P] Verify the model state is fully migrated (run `makemigrations --check`; shortener/migrations/0002_shortlink_owner.py must exist and match shortener/models.py)
- [x] T015 [P] Update shortener/admin.py to expose the new `owner` relation on `ShortLink` (shortener/admin.py)
- [x] T016 [P] Run the manual verification steps in specs/002-user-auth/quickstart.md to confirm register, login, anonymous create, token create, my links, and preserved 400/404 behaviors

---

## Files Written

- `/home/deb-admin/projects/shortit/specs/002-user-auth/tasks.md`
