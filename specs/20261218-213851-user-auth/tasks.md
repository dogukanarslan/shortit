# Tasks: User Authentication & Owned Links

**Input**: `specs/20261218-213851-user-auth/spec.md` + `specs/20261218-213851-user-auth/plan.md`  
**Feature**: Optional authentication (username, password, email). Anonymous shortening remains supported. Authenticated users can list their previously shortened links.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependency on incomplete tasks)
- **[Story]**: User story label (`US1`, `US2`, `US3`) for story-phase tasks
- Every task includes an exact file path
- No automated tests (per constitution). Verification is manual/operational.

## Key Decisions (apply during implementation)

- Use Django built-in `User` model (username/password/email + password hashing) and DRF built-in `rest_framework.authtoken` token auth. *Why*: meets required fields with no new dependency; simple/boring.
- Keep `POST /api/links/` public (`AllowAny`) but accept optional token auth so authenticated requests attach an owner. *Why*: preserves anonymous shortening while enabling ownership.
- Store ownership as nullable `owner` FK on `ShortLink` (`null=True`, `blank=True`). *Why*: existing/anonymous links have no user; PostgreSQL remains source of truth.

---

## Phase 1: Setup (Shared)

**Purpose**: Enable auth primitives in project configuration.

- [ ] T001 Add `rest_framework.authtoken` to `INSTALLED_APPS` and configure `REST_FRAMEWORK` to use `rest_framework.authentication.TokenAuthentication` (keep behavior compatible with existing public endpoints) in `config/settings.py`
- [ ] T002 [P] Confirm no new packages are required for token auth; keep `requirements.txt` unchanged in `requirements.txt`

**Checkpoint**: Project settings support DRF token auth.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Data model and shared behavior required by all user stories.

**⚠️ CRITICAL**: Complete before user-story work.

- [ ] T003 Add nullable `owner` foreign key (`settings.AUTH_USER_MODEL`, `null=True`, `blank=True`, `on_delete=models.CASCADE`, `related_name="short_links"`) to `ShortLink` in `shortener/models.py` (key decision: nullable preserves anonymous links)
- [ ] T004 Create schema migration for the new `owner` field in `shortener/migrations/0002_shortlink_owner.py` (generate via `python manage.py makemigrations shortener`)
- [ ] T005 [P] Update `ShortLink` admin to display `owner` and `created_at` for manual verification in `shortener/admin.py`
- [ ] T006 [P] Update short-link creation flow to resolve owner safely (`request.user` if authenticated, else `None`) while keeping the endpoint anonymous-accessible in `shortener/views.py`

**Checkpoint**: `ShortLink` supports optional ownership and existing anonymous creation still works.

---

## Phase 3: User Story 1 - Register and sign in (Priority: P1) 🎯 MVP

**Goal**: A user can register with username/password/email and obtain an auth token.

**Independent Test**: `POST /api/auth/register/` with username/password/email creates a user (201, no password in response); `POST /api/auth/login/` returns a token for valid credentials.

### Implementation

- [ ] T007 [US1] Create registration serializer that accepts `username`, `password` (write-only, min validation as appropriate), and required/validated `email`; create user with hashed password in `shortener/serializers.py`
- [ ] T008 [US1] Create registration view (`POST`) returning minimal user info (`id`, `username`, `email`) with 201 and clear validation errors in `shortener/views.py`
- [ ] T009 [US1] Add login endpoint using DRF `ObtainAuthToken` (or small wrapper) returning `{"token": ...}` for valid credentials in `shortener/views.py`
- [ ] T010 [US1] Wire auth routes `POST /api/auth/register/` and `POST /api/auth/login/` in `shortener/urls.py` (keep existing routes intact)
- [ ] T011 [US1] Confirm registration/login errors are clear for missing fields, invalid email, duplicate username, and bad credentials in `shortener/serializers.py`

**Checkpoint**: Users can register and log in to receive a token.

---

## Phase 4: User Story 2 - Shorten links anonymously or as an authenticated user (Priority: P1)

**Goal**: Anonymous shortening still works; authenticated shortening stores the owner.

**Independent Test**: Anonymous `POST /api/links/` returns 201 with `owner` null in DB; authenticated `POST /api/links/` with `Authorization: Token <token>` returns 201 and stores `owner=<user>`.

### Implementation

- [ ] T012 [US2] Configure `ShortLinkCreateView` to allow anonymous access but perform optional token authentication when credentials are provided in `shortener/views.py`
- [ ] T013 [US2] Persist owner on create (`ShortLink.objects.create(code=code, original_url=original_url, owner=owner)`) while keeping response JSON shape unchanged (`code`, `short_url`, `original_url`) in `shortener/views.py`
- [ ] T014 [US2] Add a brief code comment/rationale near owner handling explaining why create remains public and owner is nullable in `shortener/views.py`

**Checkpoint**: Both anonymous and authenticated link creation behave correctly.

---

## Phase 5: User Story 3 - List my shortened links (Priority: P2)

**Goal**: An authenticated user can list links they previously shortened.

**Independent Test**: `GET /api/links/mine/` with valid token returns only that user's links (newest first); unauthenticated request is denied.

### Implementation

- [ ] T015 [US3] Add a read serializer for listing user links with fields `code`, `short_url`, `original_url`, `created_at` in `shortener/serializers.py`
- [ ] T016 [US3] Implement authenticated list view that returns `ShortLink.objects.filter(owner=request.user).order_by("-created_at")` and builds absolute `short_url` per item in `shortener/views.py`
- [ ] T017 [US3] Wire `GET /api/links/mine/` (authenticated-only) in `shortener/urls.py`
- [ ] T018 [US3] Ensure list endpoint returns only the current user's links and returns an empty list when none exist in `shortener/views.py`

**Checkpoint**: Authenticated users can retrieve their own previously shortened links.

---

## Phase 6: Polish & Manual Verification

**Purpose**: Document and manually verify end-to-end behavior (no automated tests).

- [ ] T019 [P] Document auth endpoints and manual verification commands (register/login/create/list) in `README.md` (create if missing)
- [ ] T020 Run manual verification: migrate; register; login; anonymous create; authenticated create; list mine; confirm unauthenticated list denied; confirm invalid URL 400 and unknown code 404 still hold
- [ ] T021 Confirm constitution compliance: no automated tests added, no unused services added, Django/DRF/Postgres only, and key decisions (token auth, nullable owner, public create) documented in code/notes

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: start immediately.
- **Phase 2 (Foundational)**: depends on Phase 1 - BLOCKS user stories.
- **Phase 3 (US1)**: depends on Phase 2.
- **Phase 4 (US2)**: depends on Phase 2; verified using US1 credentials.
- **Phase 5 (US3)**: depends on US1 (auth) and US2 (ownership stored).
- **Phase 6 (Polish)**: depends on completed stories.

### User Story Dependencies

- **US1 (P1)**: register/login foundation.
- **US2 (P1)**: preserves anonymous create and adds ownership for authenticated create.
- **US3 (P2)**: depends on US1 + US2.

### Parallel Opportunities

- T002 can run with T001.
- T005 and T006 can run in parallel after T003 (different files; T006 should land after model field exists).
- T019 can run in parallel with final verification prep.

---

## Implementation Strategy

### MVP First (US1 + US2)

1. Complete Phase 1: Setup.
2. Complete Phase 2: Foundational (owner field + migration).
3. Complete Phase 3: US1 registration/login.
4. Complete Phase 4: US2 authenticated-vs-anonymous creation ownership.
5. **STOP and VALIDATE**: anonymous create still works; authenticated create stores owner.

### Incremental Delivery

1. Setup + Foundational → ownership-ready model.
2. US1 → register/login.
3. US2 → owner attached for authenticated creates, anonymous unaffected.
4. US3 → “my links” listing.
5. Polish → manual verification notes and constitution confirmation.

---

## Notes

- [P] tasks = different files / no incomplete dependency.
- [USn] labels map tasks to user stories for traceability.
- Keep changes small and DRF-idiomatic; do not add custom auth frameworks.
- Do not add Redis/RabbitMQ/Celery or automated tests.
