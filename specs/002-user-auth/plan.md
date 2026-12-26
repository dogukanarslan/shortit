# Implementation Plan: User Authentication & Owned Links

**Branch**: `002-user-auth` | **Date**: 2026-12-26 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/002-user-auth/spec.md`

## Summary

Add optional token-based authentication to the URL shortener: users register with username/password/email, sign in via DRF token auth, and can list only the short links they created. Anonymous link creation remains fully functional and ownerless.

## Technical Context

**Language/Version**: Python 3.13

**Primary Dependencies**: Django 6.1.4, DRF 3.18.3, `rest_framework.authtoken` (bundled with DRF)

**Storage**: PostgreSQL

**Testing**: none (per constitution; verification is manual)

**Target Platform**: Linux server

**Project Type**: Django web service

**Performance Goals**: N/A

**Constraints**: No new dependencies (fixed boring stack); no email verification / password reset; fixed stack rules from constitution.

**Scale/Scope**: single feature (auth + owned links on the existing shortener)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Passes. All changes stay within the fixed stack (Django 6.1.4 + DRF 3.18.3 + PostgreSQL; no new dependencies). No automated tests are added (constitution V: no test scaffolding; verification is manual). Non-obvious decisions (token mechanism, built-in User model, nullable owner FK, public create endpoint with optional auth) are documented with rationale in research.md and data-model.md, and any decision that would otherwise live only in plan.md/tasks.md is recorded in spec.md (already present).

## Project Structure

### Documentation (this feature)

```text
specs/002-user-auth/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
│   └── api.md
└── tasks.md             # Phase 2 output (NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
config/
├── settings.py
├── urls.py
└── wsgi.py

shortener/
├── models.py
├── views.py
├── serializers.py
├── urls.py
├── utils.py
├── admin.py
└── migrations/
    ├── __init__.py
    └── 0001_initial.py
    └── 0002_shortlink_owner.py        # new (owner FK on ShortLink)

manage.py
requirements.txt
docker-compose.yml
.env
Dockerfile
```

**Structure Decision**: The existing single-project layout (Django project at root, `shortener` app) is kept; no restructuring. Auth endpoints are added under `shortener` (e.g. new views/serializers/routes for register/login/mine), reusing the existing `shortener` app and URL include at repo root. The authtoken app is registered via INSTALLED_APPS and its URLs via the existing `api-auth/` DRF include; token model tables are created by the authtoken migrations.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
