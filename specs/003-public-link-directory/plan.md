# Implementation Plan: Public Link Directory

**Branch**: `003-public-link-directory` | **Date**: 2027-01-01 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/003-public-link-directory/spec.md`

## Summary

Add a public read-only listing to the existing links resource. `GET /api/links/`
will return all stored short links, newest first, including the usable short URL,
original URL, creation timestamp, and creator username or `Anonymous`. The
existing public `POST /api/links/` creation flow and short-link redirects remain
unchanged. No visibility controls, editing, deletion, pagination, or search are
introduced.

## Technical Context

**Language/Version**: Python 3.13

**Primary Dependencies**: Django 6.1.4, Django REST Framework, existing TokenAuthentication

**Storage**: PostgreSQL via the existing `ShortLink` and user records

**Testing**: Manual/operational API checks; no automated test suite per project constitution

**Target Platform**: Linux server deployed/run through Docker Compose

**Project Type**: Django REST web service

**Performance Goals**: A normal directory request should return promptly for the current small application scope; preserve database ordering by creation time.

**Constraints**: Public read access; creator attribution must not misidentify anonymous links; avoid new dependencies and abstractions; no pagination or privacy controls in this feature.

**Scale/Scope**: Existing Shortit link and account domain; one public collection containing all retained links.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **Simplicity First**: PASS — extend the existing link view/serializer and model relationship; no new service layer.
- **Fixed, Boring Stack**: PASS — remains Django/DRF with PostgreSQL and Docker Compose.
- **API & Domain Clarity**: PASS — use an explicit public GET contract and serializer fields.
- **Async & Data Boundaries**: PASS — listing is request/response work and uses PostgreSQL as the durable source.
- **No Automated Tests**: PASS — validation is documented as manual API checks; no test scaffolding is planned.
- **Decision rationale**: PASS — the public GET contract and anonymous-label behavior are documented in `research.md` and `contracts/links-list.md`.

## Project Structure

### Documentation (this feature)

```text
specs/003-public-link-directory/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
└── tasks.md
```

### Source Code (repository root)

```text
shortener/
├── models.py
├── serializers.py
├── views.py
└── urls.py
README.md
```

**Structure Decision**: Keep the feature inside the existing `shortener` Django
app. The same `/api/links/` resource supports public GET listing and existing
public POST creation, which avoids a redundant route or abstraction.

### Post-Design Constitution Re-check

- **Simplicity First**: PASS — the design adds one read representation and one
  GET behavior to existing files.
- **Fixed, Boring Stack**: PASS — no new dependency, datastore, or service.
- **API & Domain Clarity**: PASS — request, response fields, ordering, and
  anonymous behavior are specified in `contracts/links-list.md`.
- **Async & Data Boundaries**: PASS — no asynchronous work is needed; the
  existing PostgreSQL records remain the source of truth.
- **No Automated Tests**: PASS — `quickstart.md` uses manual verification only.

## Complexity Tracking

> No constitution violations.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|---|---|---|
| None | N/A | N/A |
