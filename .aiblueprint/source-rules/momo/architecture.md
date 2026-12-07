# Architecture

## When this applies

- New boundaries, dependencies, storage, integrations, or cross-cutting changes.

## Rules

- Map current imports, data flow, persistence, and callers before designing.
- Prefer existing boundaries and primitives; justify every new abstraction or dependency.
- Treat the architecture and technology choices in `plan/` as proposals until explicitly validated.
- Separate product boundaries (organizations, commercial operations, integrations, AI) and document ownership and data flows before implementation.
- Treat deployment, MLOps, native app, and third-party platform capabilities as undecided until the project confirms them.
- Record alternatives, selected design, tradeoffs, migration impact, and rollback point for risky work.
- Stop when the design depends on an unverified API, unavailable owner decision, or destructive migration.
