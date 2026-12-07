# Observability and Operations

## When this applies

- Logging, metrics, tracing, alerts, incidents, background work, external APIs, or local persistence.

## Rules

- Log actionable context and correlation identifiers without secrets or raw sensitive payloads.
- Distinguish user error, dependency failure, configuration failure, and code defect.
- For incidents: establish severity, blast radius, timeline, current mitigation, and owner before broad fixes.
- Prefer reversible mitigation and rollback before risky diagnosis in production.
- Define health signal, alert threshold, and post-change verification for operational changes.
- Record unknowns explicitly; absence of telemetry is not evidence of health.
