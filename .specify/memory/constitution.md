# Shortit Constitution

## Core Principles

### I. Simplicity First (NON-NEGOTIABLE)
- Keep code small, readable, and direct; prefer the simplest solution that meets the requirement.
- Apply YAGNI: do not add abstractions, layers, or generic frameworks "for later."
- Favor explicit Django/DRF patterns over custom indirection; duplicate a little before abstracting.
- Rationale: a small codebase is faster to understand, change, and operate.

### II. Fixed, Boring Stack
- Backend MUST use Django and Django REST Framework (DRF).
- PostgreSQL is the only primary persistent datastore.
- Redis is used for caching and ephemeral/stateful support needs (e.g., broker-adjacent or cache use cases) as explicitly required.
- RabbitMQ is the message broker; Celery is the task runner for asynchronous/background work.
- Local and deployment orchestration MUST be defined via Docker Compose.
- Rationale: a constrained, proven stack reduces integration risk and decision churn.

### III. API & Domain Clarity
- Expose functionality through clear DRF serializers, views/viewsets, and URL routing.
- Keep business rules in obvious locations (models/services close to the domain) and avoid hidden side effects.
- Validate inputs at API boundaries; return consistent, meaningful errors.
- Rationale: predictable API structure keeps behavior easy to reason about and extend.

### IV. Async & Data Boundaries
- Long-running or non-request-critical work MUST run as Celery tasks via RabbitMQ, not in request/response cycles.
- Tasks must be idempotent where practical and safe to retry.
- PostgreSQL owns durable data; Redis is not a source of truth.
- Rationale: clear boundaries prevent data loss, slow requests, and fragile background processing.

### V. No Automated Tests, But Explain Key Decisions (NON-NEGOTIABLE)
- Do not add automated test suites or test scaffolding unless the constitution is amended to require them.
- Verification is performed through manual/operational checks appropriate to the change.
- Every non-obvious implementation or architectural decision MUST include a brief rationale (code comment, doc note, or change description) covering the "why."
- Rationale: the project prioritizes speed and simplicity now, while preserving decision context.

## Technology & Operational Constraints

- **Language/Framework**: Python, Django, Django REST Framework.
- **Data**: PostgreSQL (durable), Redis (cache/ephemeral).
- **Async**: RabbitMQ + Celery for background jobs.
- **Packaging/Runtime**: Docker Compose defines services and their wiring.
- **Configuration**: Use environment variables for secrets and environment-specific settings; never hardcode secrets.
- **Observability (minimum)**: Use straightforward logging for request/task failures and key decision points; keep it simple.
- **Security basics**: Validate input, apply least privilege for service credentials, and keep dependencies minimal.

## Development Workflow

- Prefer small, vertical changes that deliver a working slice.
- Before adding a dependency, service, or abstraction, confirm it is required by the current need.
- When a change affects runtime behavior, document how to run/verify it (commands or manual steps) and note key decisions.
- Keep Docker Compose as the source of truth for how services run together.
- Code review/acceptance checks MUST confirm: stack compliance, simplicity, no unintended tests added, and documented key decisions.

## Specification Persistence Convention (Living Spec)

- `spec.md` is the contract for each feature: user scenarios, requirements, success criteria, and assumptions.
- `plan.md` and `tasks.md` are derived artifacts. They are regenerated from `spec.md` (via the Spec Kit scripts/CLI), not hand-edited to change requirements.
- When a feature's intended behavior changes, edit that feature's `spec.md` first; then regenerate or revise `plan.md` and `tasks.md` from it.
- Completed feature directories remain in the repository; each feature's `spec.md` is the lasting record.
- Any decision or rationale that would otherwise live only in `plan.md` or `tasks.md` must be recorded in that feature's `spec.md`.

## Governance

- This constitution supersedes other local practices for this project.
- Amendments require: (1) a clear description of the change, (2) rationale, (3) version bump per policy below, and (4) updates to dependent `.specify` templates/docs when affected.
- Versioning policy (semantic):
  - **MAJOR**: backward-incompatible governance change or principle removal/redefinition.
  - **MINOR**: new principle/section or materially expanded guidance.
  - **PATCH**: clarifications or wording fixes with no semantic change.
- Compliance: Every plan/spec/task review must include a Constitution Check against these principles. Violations require explicit justification and a simpler alternative considered.

**Version**: 1.1.0 | **Ratified**: 2026-12-17 | **Last Amended**: 2026-12-23
